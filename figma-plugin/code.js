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

async function importFrames(payload) {
  if (!payload || !Array.isArray(payload.frames)) {
    throw new Error('Expected a Purl figma-frames.json document');
  }
  await figma.loadFontAsync({ family: 'Inter', style: 'Regular' });
  await figma.loadFontAsync({ family: 'Inter', style: 'Bold' });
  let sectionsCreated = 0;
  let textsCreated = 0;
  let offsetX = 0;
  const createdFrames = [];
  for (const page of payload.frames) {
    const frame = figma.createFrame();
    frame.name = `Purl — ${page.name || page.slug || 'Page'}`;
    frame.resize(page.width || 1440, page.height || 900);
    frame.x = figma.viewport.center.x - 720 + offsetX;
    frame.y = figma.viewport.center.y - 450;
    frame.fills = [
      { type: 'SOLID', color: hexToRgb(page.background || '#FFFFFF') || { r: 1, g: 1, b: 1 } },
    ];
    frame.clipsContent = true;
    for (const section of page.sections || []) {
      const sectionFrame = figma.createFrame();
      sectionFrame.name = section.name || section.id || 'Section';
      sectionFrame.resize(section.width || frame.width, section.height || 400);
      sectionFrame.x = section.x || 0;
      sectionFrame.y = section.y || 0;
      sectionFrame.fills = [
        {
          type: 'SOLID',
          color: hexToRgb(section.background || '#FFFFFF') || { r: 1, g: 1, b: 1 },
        },
      ];
      frame.appendChild(sectionFrame);
      let cursorY = 48;
      for (const item of section.texts || []) {
        const text = figma.createText();
        text.fontName = { family: 'Inter', style: item.role === 'heading' ? 'Bold' : 'Regular' };
        text.characters = item.text || '';
        text.fontSize = item.role === 'heading' ? 40 : item.role === 'button' ? 16 : 18;
        const colorHex =
          item.role === 'button'
            ? section.primaryColor
            : item.role === 'heading'
              ? section.textColor
              : section.mutedColor;
        text.fills = [
          { type: 'SOLID', color: hexToRgb(colorHex || '#171614') || { r: 0.1, g: 0.1, b: 0.1 } },
        ];
        text.resize(Math.max(200, (section.width || 1440) - 96), 10);
        text.textAutoResize = 'HEIGHT';
        text.x = 48;
        text.y = cursorY;
        sectionFrame.appendChild(text);
        cursorY += Math.max(32, Math.min(120, (item.text || '').length * 0.6 + 24));
        textsCreated += 1;
      }
      sectionsCreated += 1;
    }
    createdFrames.push(frame);
    offsetX += (page.width || 1440) + 160;
  }
  if (createdFrames.length) figma.viewport.scrollAndZoomIntoView(createdFrames);
  return { frames: createdFrames.length, sections: sectionsCreated, texts: textsCreated };
}

figma.ui.onmessage = async (message) => {
  if (!message || typeof message !== 'object') return;
  if (message.type === 'close') {
    figma.closePlugin();
    return;
  }
  if (message.type !== 'import') return;
  try {
    const isFrames = message.payload && Array.isArray(message.payload.frames);
    const summary = isFrames
      ? await importFrames(message.payload)
      : await importTokens(message.payload);
    if (isFrames) {
      figma.notify(
        `Purl: ${summary.frames} frames, ${summary.sections} sections, ${summary.texts} text layers created`,
      );
    } else {
      figma.notify(
        `Purl: ${summary.colors} colors, ${summary.numbers} sizes, ${summary.strings} fonts synced`,
      );
    }
    figma.ui.postMessage({ type: 'done', summary, kind: isFrames ? 'frames' : 'tokens' });
  } catch (error) {
    figma.ui.postMessage({ type: 'error', message: String(error && error.message ? error.message : error) });
  }
};
