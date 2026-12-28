import { describe, expect, it } from 'vitest';
import { parseJson, parseJsonObject } from './json';

describe('json helpers', () => {
  it('parses valid JSON and returns null for malformed input', () => {
    expect(parseJson<{ a: number }>('{"a":1}')).toEqual({ a: 1 });
    expect(parseJson('not json')).toBeNull();
  });

  it('accepts only plain objects in parseJsonObject', () => {
    expect(parseJsonObject('{"a":1}')).toEqual({ a: 1 });
    expect(parseJsonObject('[1,2]')).toBeNull();
    expect(parseJsonObject('null')).toBeNull();
    expect(parseJsonObject('"text"')).toBeNull();
  });
});
