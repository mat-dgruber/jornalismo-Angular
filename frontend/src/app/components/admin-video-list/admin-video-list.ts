import { ChangeDetectionStrategy, Component, OnInit, inject, signal } from '@angular/core';
import { CommonModule, DatePipe } from '@angular/common';
import { RouterModule } from '@angular/router';
import { Video, VideosService } from '../../services/videos.service';

@Component({
  selector: 'app-admin-video-list',
  imports: [CommonModule, RouterModule, DatePipe],
  templateUrl: './admin-video-list.html',
  styleUrl: './admin-video-list.css',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class AdminVideoList implements OnInit {
  private readonly videosService = inject(VideosService);

  readonly videos = signal<Video[]>([]);
  readonly loading = signal(true);
  readonly errorMessage = signal<string | null>(null);
  readonly deletingSlug = signal<string | null>(null);

  ngOnInit(): void {
    this.loadVideos();
  }

  loadVideos(): void {
    this.loading.set(true);
    this.errorMessage.set(null);
    this.videosService.getVideos().subscribe({
      next: (data) => {
        this.videos.set(data);
        this.loading.set(false);
      },
      error: () => {
        this.errorMessage.set('Não foi possível carregar os vídeos.');
        this.loading.set(false);
      },
    });
  }

  deleteVideo(video: Video): void {
    if (!video.slug) return;
    if (!confirm(`Remover o vídeo "${video.titulo}"?`)) return;

    this.deletingSlug.set(video.slug);
    this.videosService.deleteVideo(video.slug).subscribe({
      next: () => {
        this.videos.update((list) => list.filter((item) => item.slug !== video.slug));
        this.deletingSlug.set(null);
      },
      error: () => {
        this.errorMessage.set('Erro ao remover o vídeo. Tente novamente.');
        this.deletingSlug.set(null);
      },
    });
  }
}
