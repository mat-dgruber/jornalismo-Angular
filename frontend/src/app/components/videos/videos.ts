import { ChangeDetectionStrategy, Component, OnInit, computed, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { Video, VideoPlataforma, VideosService } from '../../services/videos.service';
import { VideoCard } from '../video-card/video-card';

@Component({
  selector: 'app-videos',
  imports: [CommonModule, RouterModule, VideoCard],
  templateUrl: './videos.html',
  styleUrl: './videos.css',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class Videos implements OnInit {
  private readonly videosService = inject(VideosService);

  readonly videos = signal<Video[]>([]);
  readonly loading = signal(true);
  readonly errorMessage = signal<string | null>(null);
  readonly selectedPlatform = signal<'todos' | VideoPlataforma>('todos');
  readonly selectedRole = signal<string>('todos');

  readonly availableRoles = computed(() => {
    const roles = new Set<string>();
    for (const v of this.videos()) {
      const role = (v.papel || '').trim();
      if (role) roles.add(role);
    }
    return Array.from(roles).sort((a, b) => a.localeCompare(b, 'pt-BR'));
  });

  readonly filteredVideos = computed(() => {
    const platform = this.selectedPlatform();
    const role = this.selectedRole();
    return this.videos().filter((v) => {
      const matchesPlatform = platform === 'todos' || v.plataforma === platform;
      const matchesRole = role === 'todos' || (v.papel || '').trim().toLowerCase() === role.toLowerCase();
      return matchesPlatform && matchesRole;
    });
  });

  readonly hasActiveFilters = computed(
    () => this.selectedPlatform() !== 'todos' || this.selectedRole() !== 'todos'
  );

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
        this.errorMessage.set('Não foi possível carregar os vídeos no momento.');
        this.loading.set(false);
      },
    });
  }

  selectPlatform(platform: 'todos' | VideoPlataforma): void {
    this.selectedPlatform.set(platform);
  }

  selectRole(role: string): void {
    this.selectedRole.set(role);
  }

  clearFilters(): void {
    this.selectedPlatform.set('todos');
    this.selectedRole.set('todos');
  }
}
