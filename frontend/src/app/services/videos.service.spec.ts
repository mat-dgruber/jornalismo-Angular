import { TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { VideosService } from './videos.service';
import { environment } from '../../environments/environment';

describe('VideosService', () => {
  let service: VideosService;
  let httpMock: HttpTestingController;
  const baseUrl = `${environment.apiUrl}/api/videos/`;

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [provideHttpClient(), provideHttpClientTesting()],
    });
    service = TestBed.inject(VideosService);
    httpMock = TestBed.inject(HttpTestingController);
  });

  afterEach(() => {
    httpMock.verify();
  });

  it('deve listar vídeos aplicando filtros de query params', () => {
    service
      .getVideos({
        plataforma: 'youtube',
        papel: 'Entrevistada',
        destaque: true,
        priorizar_destaque: true,
        limit: 4,
      })
      .subscribe((videos) => expect(videos.length).toBe(0));

    const req = httpMock.expectOne((r) => r.url === baseUrl);
    expect(req.request.method).toBe('GET');
    expect(req.request.params.get('plataforma')).toBe('youtube');
    expect(req.request.params.get('papel')).toBe('Entrevistada');
    expect(req.request.params.get('destaque')).toBe('true');
    expect(req.request.params.get('priorizar_destaque')).toBe('true');
    expect(req.request.params.get('limit')).toBe('4');
    req.flush([]);
  });

  it('deve buscar metadados via preview-metadata e executar CRUD', () => {
    service.previewMetadata('https://youtu.be/dQw4w9WgXcQ').subscribe();
    const previewReq = httpMock.expectOne(`${baseUrl}preview-metadata/`);
    expect(previewReq.request.method).toBe('POST');
    previewReq.flush({
      url_normalizada: 'https://www.youtube.com/watch?v=dQw4w9WgXcQ',
      plataforma: 'youtube',
      formato: 'horizontal',
      titulo: 'Teste',
      thumbnail_url: 'https://i.ytimg.com/vi/dQw4w9WgXcQ/hqdefault.jpg',
      canal_veiculo: 'Canal',
      capa_baixada_automaticamente: false,
      aviso: null,
    });

    service.getVideo('meu-video').subscribe();
    httpMock.expectOne(`${baseUrl}meu-video/`).flush({});

    service.createVideo(new FormData()).subscribe();
    expect(httpMock.expectOne(baseUrl).request.method).toBe('POST');

    service.updateVideo('meu-video', new FormData()).subscribe();
    expect(httpMock.expectOne(`${baseUrl}meu-video/`).request.method).toBe('PATCH');

    service.deleteVideo('meu-video').subscribe();
    expect(httpMock.expectOne(`${baseUrl}meu-video/`).request.method).toBe('DELETE');
  });
});
