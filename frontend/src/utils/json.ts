/** Parse JSON without throwing; returns null for malformed input. */
export function parseJson<T>(value: string): T | null {
  try {
    return JSON.parse(value) as T;
  } catch {
    return null;
  }
}

/** Parse a JSON object, rejecting arrays and primitive payloads. */
export function parseJsonObject(value: string): Record<string, unknown> | null {
  const parsed = parseJson<unknown>(value);
  if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) return null;
  return parsed as Record<string, unknown>;
}
