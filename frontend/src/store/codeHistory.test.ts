import { beforeEach, describe, expect, it } from 'vitest';
import { useAppStore } from './appStore';

beforeEach(() => {
  useAppStore.setState({
    currentCode: '',
    codeHistory: [],
    codeHistoryIndex: -1,
    codeDirty: false,
    pages: [],
    activePageSlug: null,
  });
});

describe('code history', () => {
  it('commits snapshots and supports undo/redo', () => {
    const store = useAppStore.getState();
    store.setCurrentCode('<html>v1</html>', { resetHistory: true });
    store.commitCode('<html>v2</html>');
    store.commitCode('<html>v3</html>');

    expect(useAppStore.getState().codeHistory).toEqual([
      '<html>v1</html>',
      '<html>v2</html>',
      '<html>v3</html>',
    ]);
    expect(useAppStore.getState().codeHistoryIndex).toBe(2);

    useAppStore.getState().undoCode();
    expect(useAppStore.getState().currentCode).toBe('<html>v2</html>');
    useAppStore.getState().undoCode();
    expect(useAppStore.getState().currentCode).toBe('<html>v1</html>');
    useAppStore.getState().redoCode();
    expect(useAppStore.getState().currentCode).toBe('<html>v2</html>');
  });

  it('drops redo entries after a new commit and syncs the active page', () => {
    useAppStore.setState({
      activePageSlug: 'home',
      pages: [
        {
          id: 1,
          project_id: 1,
          slug: 'home',
          title: 'Home',
          html: '<html>v1</html>',
          order: 0,
          is_home: true,
        },
      ],
    });
    const store = useAppStore.getState();
    store.setCurrentCode('<html>v1</html>', { resetHistory: true });
    store.commitCode('<html>v2</html>');
    store.undoCode();
    store.commitCode('<html>v3</html>');

    expect(useAppStore.getState().codeHistory).toEqual(['<html>v1</html>', '<html>v3</html>']);
    expect(useAppStore.getState().pages[0].html).toBe('<html>v3</html>');
    useAppStore.getState().undoCode();
    expect(useAppStore.getState().pages[0].html).toBe('<html>v1</html>');
    useAppStore.getState().redoCode();
    expect(useAppStore.getState().pages[0].html).toBe('<html>v3</html>');
  });
});
