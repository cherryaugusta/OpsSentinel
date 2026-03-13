import { Component, computed, effect, inject, signal } from '@angular/core';
import { IncidentApi } from '../core/incident-api';
import type { Incident } from '../core/api.types';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  template: `
    <main class="container">
      <h1>OpsSentinel</h1>

      <section class="panel">
        <h2>Incidents ({{ count() }})</h2>
        <button (click)="refresh()">Refresh</button>

        @if (loading()) {
          <div>Loading...</div>
        }

        @if (error(); as e) {
          <div class="error">{{ e }}</div>
        }

        <ul>
          @for (i of incidents(); track i.id) {
            <li>
              <strong>{{ i.severity }}</strong>
              <span>({{ i.status }})</span>
              <div>{{ i.title }}</div>
              <small>Opened: {{ i.opened_at }}</small>
            </li>
          }
        </ul>
      </section>

      <section class="panel">
        <h2>Live (WebSockets)</h2>
        <p>Backend endpoints:</p>
        <ul>
          <li><code>/ws/live/events/</code></li>
          <li><code>/ws/live/incidents/</code></li>
        </ul>
        <p class="muted">UI streaming is intentionally not implemented yet in this bootstrap.</p>
      </section>
    </main>
  `,
})
export class DashboardComponent {
  private readonly api = inject(IncidentApi);

  readonly incidents = signal<Incident[]>([]);
  readonly loading = signal<boolean>(false);
  readonly error = signal<string | null>(null);

  readonly count = computed(() => this.incidents().length);

  constructor() {
    effect(() => void this.count());
    this.refresh();
  }

  refresh(): void {
    this.loading.set(true);
    this.error.set(null);

    this.api.listIncidents().subscribe({
      next: (data) => {
        this.incidents.set(data);
        this.loading.set(false);
      },
      error: () => {
        this.error.set('Failed to load incidents.');
        this.loading.set(false);
      },
    });
  }
}
