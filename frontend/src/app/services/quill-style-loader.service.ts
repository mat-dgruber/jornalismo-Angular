import { DOCUMENT, isPlatformBrowser } from '@angular/common';
import { Injectable, PLATFORM_ID, inject } from '@angular/core';

const QUILL_LINK_ID = 'quill-snow-theme-css';
const QUILL_CSS_HREF = '/assets/quill/quill.snow.css';

@Injectable({
  providedIn: 'root',
})
export class QuillStyleLoaderService {
  private readonly document = inject(DOCUMENT);
  private readonly platformId = inject(PLATFORM_ID);

  ensureLoaded(): void {
    if (!isPlatformBrowser(this.platformId)) {
      return;
    }
    if (this.document.getElementById(QUILL_LINK_ID)) {
      return;
    }
    const link = this.document.createElement('link');
    link.id = QUILL_LINK_ID;
    link.rel = 'stylesheet';
    link.href = QUILL_CSS_HREF;
    this.document.head.appendChild(link);
  }
}
