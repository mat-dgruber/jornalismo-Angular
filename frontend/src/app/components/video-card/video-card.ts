import { ChangeDetectionStrategy, Component, computed, input, signal } from '@angular/core';
import { CommonModule, DatePipe } from '@angular/common';
import { Video } from '../../services/videos.service';

@Component({
  selector: 'app-video-card',
  imports: [CommonModule, DatePipe],
  templateUrl: './video-card.html',
  styleUrl: './video-card.css',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class VideoCard {
  readonly video = input.required<Video>();
  readonly imageFailed = signal(false);

  readonly platformLabel = computed(() =>
    this.video().plataforma === 'youtube' ? 'YouTube' : 'Instagram'
  );

  readonly formatBadge = computed(() => {
    const v = this.video();
    if (v.formato !== 'vertical') return null;
    return v.plataforma === 'youtube' ? 'Short' : 'Reel';
  });

  readonly ariaLabel = computed(() =>
    `Assistir '${this.video().titulo}' no ${this.platformLabel()} (abre em nova aba)`
  );

  readonly hasCover = computed(() => !!this.video().capa_url && !this.imageFailed());

  onImageError(): void {
    this.imageFailed.set(true);
  }
}
