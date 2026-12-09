import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

export interface Clause { type: string; text: string; risk: 'low' | 'medium' | 'high'; }
export interface ClauseReview {
  clauses: Clause[];
  high_risk_count: number;
  recommendation: string;
  disclaimer: string;
}

@Injectable({ providedIn: 'root' })
export class ClauseService {
  private http = inject(HttpClient);

  review(text: string): Observable<ClauseReview> {
    return this.http.post<ClauseReview>('/api/legal/clauses', { text });
  }
}
