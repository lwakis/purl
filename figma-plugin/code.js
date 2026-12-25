figma.showUI(__html__, { width: 420, height: 580, themeColors: true });

function hexToRgb(hex) {
  const raw = String(hex || '').replace('#', '').trim();
  const value = raw.length === 3 ? raw.split('').map((c) => c + c).join('') : raw;
  if (!/^[0-9a-fA-F]{6}$/.test(value)) return null;
  return {
    r: parseInt(value.slice(0, 2), 16) / 255,
    g: parseInt(value.slice(2, 4), 16) / 255,
    b: parseInt(value.slice(4, 6), 16) / 255,
  };
}

function parsePx(value) {
  const match = String(value || '').match(/-?\d+(\.\d+)?/);
  return match ? Number(match[0]) : null;
}

function findOrCreateCollection(name) {
  const collections = figma.variables.getLocalVariableCollections();
  const existing = collections.find((item) => item.name === name);
  if (existing) return existing;
  return figma.variables.createVariableCollection(name);
}

function findOrCreateVariable(collection, name, type) {
  const existingIds = collection.variableIds || [];
  for (const id of existingIds) {
    const variable = figma.variables.getVariableById(id);
    if (variable && variable.name === name) return variable;
  }
  return figma.variables.createVariable(name, collection, type);
}

function upsertPaintStyle(name, rgb) {
  const styles = figma.getLocalPaintStyles();
  let style = styles.find((item) => item.name === name);
  if (!style) style = figma.createPaintStyle();
  style.name = name;
  style.paints = [{ type: 'SOLID', color: rgb }];
  return style;
}

async function importTokens(payload) {
  if (!payload || typeof payload !== 'object' || !payload.variables) {
    throw new Error('Expected a Purl figma-variables.json document');
  }
  const collectionName = `Purl — ${payload.name || 'Design system'}`;
  const collection = findOrCreateCollection(collectionName);
  const modeId = collection.modes[0].modeId;
  let colors = 0;
  let numbers = 0;
  let strings = 0;

  for (const [key, token] of Object.entries(payload.variables)) {
    if (!token || typeof token !== 'object') continue;
    const type = token.type;
    const value = token.value;
    if (type === 'color') {
      const rgb = hexToRgb(value);
      if (!rgb) continue;
      const variable = findOrCreateVariable(collection, key, 'COLOR');
      variable.setValueForMode(modeId, { ...rgb, a: 1 });
      upsertPaintStyle(`Purl/${key}`, rgb);
      colors += 1;
    } else if (type === 'spacing' || type === 'borderRadius') {
      const number = parsePx(value);
      if (number === null) continue;
      const variable = findOrCreateVariable(collection, key, 'FLOAT');
      variable.setValueForMode(modeId, number);
      numbers += 1;
    } else if (type === 'fontFamilies') {
      const variable = findOrCreateVariable(collection, key, 'STRING');
      variable.setValueForMode(modeId, String(value || ''));
      strings += 1;
    }
  }

  return { collection: collectionName, colors, numbers, strings };
}

figma.ui.onmessage = async (message) => {
  if (!message || typeof message !== 'object') return;
  if (message.type === 'close') {
    figma.closePlugin();
    return;
  }
  if (message.type !== 'import') return;
  try {
    const summary = await importTokens(message.payload);
    figma.notify(
      `Purl: ${summary.colors} colors, ${summary.numbers} sizes, ${summary.strings} fonts synced`,
    );
    figma.ui.postMessage({ type: 'done', summary });
  } catch (error) {
    figma.ui.postMessage({ type: 'error', message: String(error && error.message ? error.message : error) });
  }
};
