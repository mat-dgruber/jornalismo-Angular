import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { ArtigosService, Artigo } from '../../services/artigos.service';
import { SeoService } from '../../services/seo.service';

@Component({
  selector: 'app-artigos',
  standalone: true,
  imports: [RouterLink, CommonModule],
  templateUrl: './artigos.html',
  styleUrl: './artigos.css'
})
export class Artigos implements OnInit {
  articles: Artigo[] = [];
  selectedPublication = 'Todos';
  private artigosService = inject(ArtigosService);
  private seoService = inject(SeoService);

  get publicationFilters(): string[] {
    const locals = Array.from(
      new Set(
        this.articles
          .map((a) => a.local_publicacao?.trim())
          .filter((v): v is string => Boolean(v))
      )
    );
    return ['Todos', ...locals];
  }

  get filteredArticles(): Artigo[] {
    if (this.selectedPublication === 'Todos') {
      return this.articles;
    }
    return this.articles.filter(
      (a) => a.local_publicacao?.trim() === this.selectedPublication
    );
  }

  ngOnInit(): void {
    this.seoService.updateSeo({
      title: 'Artigos | Maria Izabela',
      description: 'Leia as reflexões e reportagens mais recentes de Maria Izabela sobre comunicação, sociedade e jornalismo.',
      url: '/artigos'
    });
    this.artigosService.getArtigos().subscribe((data) => {
      this.articles = [...data].reverse();
    });
  }

  selectPublication(pub: string): void {
    this.selectedPublication = pub;
  }

  calculateReadTime(content?: string): string {
    if (!content) {
      return '2 min';
    }
    const text = content.replace(/<[^>]*>/g, ' ').trim();
    const words = text ? text.split(/\s+/).length : 0;
    const minutes = Math.max(1, Math.ceil(words / 200));
    return `${minutes} min`;
  }
}
