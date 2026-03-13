import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import type { Incident, LogEvent } from './api.types';

@Injectable({ providedIn: 'root' })
export class IncidentApi {
  private readonly http = inject(HttpClient);
  private readonly baseUrl = '/api/incidents';

  listIncidents(): Observable<Incident[]> {
    return this.http.get<Incident[]>(`${this.baseUrl}/incidents/`);
  }

  getIncident(id: string): Observable<Incident> {
    return this.http.get<Incident>(`${this.baseUrl}/incidents/${id}/`);
  }

  updateIncident(id: string, patch: Partial<Incident>): Observable<Incident> {
    return this.http.patch<Incident>(`${this.baseUrl}/incidents/${id}/`, patch);
  }

  listEvents(): Observable<LogEvent[]> {
    return this.http.get<LogEvent[]>(`${this.baseUrl}/events/`);
  }

  createEvent(evt: Omit<LogEvent, 'id' | 'created_at'>): Observable<LogEvent> {
    return this.http.post<LogEvent>(`${this.baseUrl}/events/`, evt);
  }

  evaluateEvent(id: string): Observable<{ opened_incident: Incident | null }> {
    return this.http.post<{ opened_incident: Incident | null }>(
      `${this.baseUrl}/events/${id}/evaluate/`,
      {},
    );
  }
}
