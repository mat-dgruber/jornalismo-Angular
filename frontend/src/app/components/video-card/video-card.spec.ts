import { ComponentFixture, TestBed } from '@angular/core/testing';
import { VideoCard } from './video-card';
import { Video } from '../../services/videos.service';

describe('VideoCard', () => {
  let component: VideoCard;
  let fixture: ComponentFixture<VideoCard>;

  const ytShort: Video = {
    titulo: 'Short Especial',
    descricao: 'Participação rápida',
    url_video: 'https://www.youtube.com/shorts/AbCdEf12345',
    plataforma: 'youtube',
    formato: 'vertical',
    capa_url: 'https://i.ytimg.com/vi/AbCdEf12345/hqdefault.jpg',
    canal_veiculo: 'Canal',
    papel: 'Entrevistada',
    data_aparicao: '2026-08-10',
    destaque: true,
    slug: 'short-especial',
  };

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [VideoCard],
    }).compileComponents();

    fixture = TestBed.createComponent(VideoCard);
    component = fixture.componentInstance;
    fixture.componentRef.setInput('video', ytShort);
    fixture.detectChanges();
  });

  it('deve renderizar badge Short e aria-label descritivo', () => {
    expect(component.platformLabel()).toBe('YouTube');
    expect(component.formatBadge()).toBe('Short');
    expect(component.ariaLabel()).toContain('YouTube');
    expect(component.hasCover()).toBeTrue();
  });

  it('deve cair para placeholder quando a capa falhar', () => {
    component.onImageError();
    expect(component.hasCover()).toBeFalse();
  });

  it('deve exibir Reel para vídeo vertical do Instagram', () => {
    fixture.componentRef.setInput('video', {
      ...ytShort,
      plataforma: 'instagram',
      capa_url: null,
    });
    fixture.detectChanges();
    expect(component.platformLabel()).toBe('Instagram');
    expect(component.formatBadge()).toBe('Reel');
  });
});
