import { HttpClient, provideHttpClient, withInterceptors } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed, fakeAsync, tick } from '@angular/core/testing';
import { environment } from '../../environments/environment';
import { resilienceInterceptor } from './resilience.interceptor';

describe('resilienceInterceptor', () => {
  let http: HttpClient;
  let httpMock: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [
        provideHttpClient(withInterceptors([resilienceInterceptor])),
        provideHttpClientTesting(),
      ],
    });
    http = TestBed.inject(HttpClient);
    httpMock = TestBed.inject(HttpTestingController);
  });

  afterEach(() => {
    httpMock.verify();
  });

  it('passes through non-API requests without retry', () => {
    let failed = false;
    http.get('https://external.example.com/data').subscribe({
      error: () => {
        failed = true;
      },
    });

    const req = httpMock.expectOne('https://external.example.com/data');
    req.flush('fail', { status: 503, statusText: 'Unavailable' });
    expect(failed).toBeTrue();
  });

  it('does not retry POST requests on 5xx errors', () => {
    let failed = false;
    http.post(`${environment.apiUrl}/api/blog/`, { title: 'x' }).subscribe({
      error: () => {
        failed = true;
      },
    });

    const req = httpMock.expectOne(`${environment.apiUrl}/api/blog/`);
    req.flush('fail', { status: 500, statusText: 'Server Error' });
    expect(failed).toBeTrue();
  });

  it('does not retry GET requests on 4xx errors', () => {
    let failed = false;
    http.get(`${environment.apiUrl}/api/blog/missing/`).subscribe({
      error: () => {
        failed = true;
      },
    });

    const req = httpMock.expectOne(`${environment.apiUrl}/api/blog/missing/`);
    req.flush('not found', { status: 404, statusText: 'Not Found' });
    expect(failed).toBeTrue();
  });

  it('retries GET requests on 5xx and succeeds on retry', fakeAsync(() => {
    let result: unknown;
    http.get(`${environment.apiUrl}/api/artigos/`).subscribe((data) => {
      result = data;
    });

    const first = httpMock.expectOne(`${environment.apiUrl}/api/artigos/`);
    first.flush('error', { status: 503, statusText: 'Unavailable' });

    tick(400);

    const retry = httpMock.expectOne(`${environment.apiUrl}/api/artigos/`);
    retry.flush([{ slug: 'ok' }]);

    expect(result).toEqual([{ slug: 'ok' }]);
  }));
});
