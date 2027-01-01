import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { of, throwError } from 'rxjs';
import { Videos } from './videos';
import { Video, VideosService } from '../../services/videos.service';

describe('Videos', () => {
  let component: Videos;
  let fixture: ComponentFixture<Videos>;
  let videosServiceSpy: jasmine.SpyObj<VideosService>;

  const mockVideos: Video[] = [
    {
      id: 1,
      titulo: 'Entrevista YT',
      descricao: 'Desc 1',
      url_video: 'https://www.youtube.com/watch?v=dQw4w9WgXcQ',
      plataforma: 'youtube',
      formato: 'horizontal',
      capa_url: 'https://i.ytimg.com/vi/dQw4w9WgXcQ/hqdefault.jpg',
      papel: 'Entrevistada',
      data_aparicao: '2026-06-01',
      destaque: true,
      slug: 'entrevista-yt',
    },
    {
      id: 2,
      titulo: 'Reel Bastidores',
      descricao: 'Desc 2',
      url_video: 'https://www.instagram.com/reel/C9xAbCdEf12/',
      plataforma: 'instagram',
      formato: 'vertical',
      capa_url: null,
      papel: 'Repórter',
      data_aparicao: '2026-07-01',
      destaque: false,
      slug: 'reel-bastidores',
    },
  ];

  beforeEach(async () => {
    videosServiceSpy = jasmine.createSpyObj('VideosService', ['getVideos']);
    videosServiceSpy.getVideos.and.returnValue(of(mockVideos));

    await TestBed.configureTestingModule({
      imports: [Videos],
      providers: [provideRouter([]), { provide: VideosService, useValue: videosServiceSpy }],
    }).compileComponents();

    fixture = TestBed.createComponent(Videos);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('deve carregar vídeos e listar papéis disponíveis', () => {
    expect(component.videos().length).toBe(2);
    expect(component.availableRoles()).toEqual(['Entrevistada', 'Repórter']);
    expect(component.filteredVideos().length).toBe(2);
  });

  it('deve filtrar por plataforma e papel e limpar filtros', () => {
    component.selectPlatform('instagram');
    expect(component.filteredVideos().length).toBe(1);
    expect(component.hasActiveFilters()).toBeTrue();

    component.selectRole('Entrevistada');
    expect(component.filteredVideos().length).toBe(0);

    component.clearFilters();
    expect(component.filteredVideos().length).toBe(2);
    expect(component.hasActiveFilters()).toBeFalse();
  });

  it('deve exibir erro quando API falhar', () => {
    videosServiceSpy.getVideos.and.returnValue(throwError(() => new Error('fail')));
    component.loadVideos();
    expect(component.errorMessage()).toBeTruthy();
    expect(component.loading()).toBeFalse();
  });
});
