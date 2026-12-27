import type { PreviewSize } from './types';

/** Mirrors backend/app/constants.py so client and server enforce the same limits. */
export const MAX_PROMPT_LENGTH = 2000;
export const MAX_ATTACHMENTS = 8;
export const MAX_ATTACHMENT_BYTES = 5 * 1024 * 1024;
export const MAX_ASSET_BYTES = MAX_ATTACHMENT_BYTES;
export const MAX_UPLOAD_BYTES = 2 * 1024 * 1024;

export const PREVIEW_SIZE_CYCLE: PreviewSize[] = ['desktop', 'tablet', 'mobile'];
export const PREVIEW_WIDTHS: Record<PreviewSize, string> = {
  desktop: '100%',
  tablet: '768px',
  mobile: '375px',
};
