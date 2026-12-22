import { DOCUMENT } from '@angular/common';
import { PLATFORM_ID } from '@angular/core';
import { TestBed } from '@angular/core/testing';
import { QuillStyleLoaderService } from './quill-style-loader.service';

describe('QuillStyleLoaderService', () => {
  afterEach(() => {
    const doc = TestBed.inject(DOCUMENT);
    doc.getElementById('quill-snow-theme-css')?.remove();
  });

  it('adds the stylesheet link once in the browser', () => {
    TestBed.configureTestingModule({
      providers: [{ provide: PLATFORM_ID, useValue: 'browser' }],
    });
    const service = TestBed.inject(QuillStyleLoaderService);
    const doc = TestBed.inject(DOCUMENT);
    doc.getElementById('quill-snow-theme-css')?.remove();

    service.ensureLoaded();
    service.ensureLoaded();

    const links = doc.querySelectorAll('#quill-snow-theme-css');
    expect(links.length).toBe(1);
    expect(links[0].getAttribute('href')).toContain('assets/quill/quill.snow.css');
  });

  it('does nothing on the server platform', () => {
    TestBed.configureTestingModule({
      providers: [{ provide: PLATFORM_ID, useValue: 'server' }],
    });
    const service = TestBed.inject(QuillStyleLoaderService);
    const doc = TestBed.inject(DOCUMENT);
    doc.getElementById('quill-snow-theme-css')?.remove();

    service.ensureLoaded();

    expect(doc.getElementById('quill-snow-theme-css')).toBeNull();
  });
});
