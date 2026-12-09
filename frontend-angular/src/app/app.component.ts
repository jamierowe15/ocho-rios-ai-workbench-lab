import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ClauseReview, ClauseService } from './clause.service';

const SAMPLE = `This Agreement will automatically renew for successive one-year terms unless either party gives notice.
The Provider's total liability shall not exceed the fees paid in the three months preceding the claim.
The Customer shall indemnify the Provider against all third-party claims.
Customer data may be stored and processed outside Canada in Provider data centres.
This Agreement is governed by the laws of the Province of Ontario.`;

@Component({
  selector: 'app-root',
  imports: [FormsModule],
  template: `
    <main>
      <h1>Contract clause review</h1>
      <p class="muted">Paste a contract. The assistant flags key clauses and rates their risk.
        <a href="/app/">Back to workbench</a></p>
      <textarea [(ngModel)]="text" rows="9"></textarea>
      <button (click)="review()" [disabled]="busy()">{{ busy() ? 'Reviewing…' : 'Review contract' }}</button>
      @if (error()) { <p class="error">{{ error() }}</p> }
      @if (result(); as r) {
        <section class="card">
          <p class="rec" [class.high]="r.high_risk_count > 0">{{ r.recommendation }}
            ({{ r.high_risk_count }} high-risk clause{{ r.high_risk_count === 1 ? '' : 's' }})</p>
          <table>
            <thead><tr><th>Clause</th><th>Risk</th><th>Text</th></tr></thead>
            <tbody>
              @for (c of r.clauses; track c.type) {
                <tr><td>{{ c.type }}</td><td><span class="pill {{ c.risk }}">{{ c.risk }}</span></td><td>{{ c.text }}</td></tr>
              }
            </tbody>
          </table>
          <p class="muted">{{ r.disclaimer }}</p>
        </section>
      }
    </main>
  `,
  styles: [`
    main { max-width: 900px; margin: 0 auto; padding: 24px; }
    h1 { color: #0b6e4f; }
    textarea { width: 100%; box-sizing: border-box; padding: 10px; font: inherit; border-radius: 6px; border: 1px solid #b8c7c1; }
    button { margin-top: 8px; background: #0b6e4f; color: #fff; border: 0; border-radius: 6px; padding: 8px 14px; cursor: pointer; }
    .card { background: #fff; border-radius: 10px; padding: 16px; margin-top: 16px; box-shadow: 0 1px 3px #0002; }
    table { width: 100%; border-collapse: collapse; font-size: 14px; }
    th, td { text-align: left; padding: 6px; border-bottom: 1px solid #e3e9e6; vertical-align: top; }
    .pill { padding: 2px 8px; border-radius: 10px; font-size: 12px; }
    .low { background: #d9f2e6; } .medium { background: #fff1cc; } .high { background: #fbd9d9; }
    .rec { font-weight: 700; } .rec.high { color: #a40000; }
    .muted { color: #5b6b66; font-size: 14px; } .error { color: #a40000; }
  `],
})
export class AppComponent {
  private service = inject(ClauseService);
  text = SAMPLE;
  busy = signal(false);
  error = signal('');
  result = signal<ClauseReview | null>(null);

  review(): void {
    this.busy.set(true);
    this.error.set('');
    this.service.review(this.text).subscribe({
      next: (r) => { this.result.set(r); this.busy.set(false); },
      error: (e) => { this.error.set(e?.error?.detail ?? 'Review failed'); this.busy.set(false); },
    });
  }
}
