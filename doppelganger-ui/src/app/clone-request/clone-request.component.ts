import { Component, signal, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';
import { MatButtonModule } from '@angular/material/button';
import { MatInputModule } from '@angular/material/input';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatCardModule } from '@angular/material/card';
import { MatChipsModule } from '@angular/material/chips';
import { MatIconModule } from '@angular/material/icon';
import { MatSliderModule } from '@angular/material/slider';
import { MatTableModule } from '@angular/material/table';
import { MatTabsModule } from '@angular/material/tabs';
import { MatBadgeModule } from '@angular/material/badge';
import { MatListModule } from '@angular/material/list';

interface CloneResponse {
  status: string;
  om_url: string;
  sandbox_table_fqn: string;
  has_pii: boolean;
  pii_tags: string[];
  error: string;
}

interface TableInfo {
  fqn: string;
  name: string;
  schema: string;
  has_pii: boolean;
  pii_count: number;
  column_count: number;
}

interface SampleData {
  columns: string[];
  data: any[];
  row_count: number;
}

@Component({
  selector: 'app-clone-request',
  standalone: true,
  imports: [
    CommonModule,
    FormsModule,
    MatButtonModule,
    MatInputModule,
    MatFormFieldModule,
    MatProgressSpinnerModule,
    MatCardModule,
    MatChipsModule,
    MatIconModule,
    MatSliderModule,
    MatTableModule,
    MatTabsModule,
    MatBadgeModule,
    MatListModule
  ],
  templateUrl: './clone-request.component.html',
  styleUrls: ['./clone-request.component.scss']
})
export class CloneRequestComponent implements OnInit {
  // Form fields
  tableFqn = '';
  userEmail = '';
  rowCount = 1000;
  
  // State
  loading = signal(false);
  result = signal<CloneResponse | null>(null);
  errorMsg = signal('');
  
  // Table catalog
  tables = signal<TableInfo[]>([]);
  loadingTables = signal(false);
  
  // Sample data
  realData = signal<SampleData | null>(null);
  syntheticData = signal<SampleData | null>(null);
  loadingSamples = signal(false);
  
  // UI state
  selectedTab = signal(0);

  private readonly API_URL = 'http://localhost:8000';

  constructor(private http: HttpClient) {}

  ngOnInit(): void {
    this.loadTables();
  }

  loadTables(): void {
    this.loadingTables.set(true);
    this.http.get<{tables: TableInfo[]}>(`${this.API_URL}/api/tables`).subscribe({
      next: (res) => {
        this.tables.set(res.tables);
        this.loadingTables.set(false);
      },
      error: (err) => {
        console.error('Error loading tables:', err);
        this.loadingTables.set(false);
      }
    });
  }

  selectTable(table: TableInfo): void {
    this.tableFqn = table.fqn;
    this.selectedTab.set(1); // Switch to synthesis tab
  }

  requestClone(): void {
    if (!this.tableFqn || !this.userEmail) {
      this.errorMsg.set('Please fill in all fields');
      return;
    }

    this.loading.set(true);
    this.result.set(null);
    this.errorMsg.set('');
    this.realData.set(null);
    this.syntheticData.set(null);

    this.http.post<CloneResponse>(`${this.API_URL}/api/clone`, {
      table_fqn: this.tableFqn,
      user_email: this.userEmail,
      row_count: this.rowCount
    }).subscribe({
      next: (res) => {
        this.result.set(res);
        this.loading.set(false);
        
        // Load sample data for comparison
        if (res.status === 'success') {
          this.loadSampleData();
          this.selectedTab.set(2); // Switch to comparison tab
        }
      },
      error: (err) => {
        this.errorMsg.set(err.error?.detail || 'Unexpected error occurred');
        this.loading.set(false);
      }
    });
  }

  loadSampleData(): void {
    if (!this.tableFqn) return;
    
    this.loadingSamples.set(true);
    
    // Load real data
    this.http.get<SampleData>(`${this.API_URL}/api/sample-data/real?table_fqn=${this.tableFqn}`).subscribe({
      next: (data) => {
        this.realData.set(data);
      },
      error: (err) => console.error('Error loading real data:', err)
    });
    
    // Load synthetic data
    this.http.get<SampleData>(`${this.API_URL}/api/sample-data/synthetic?table_fqn=${this.tableFqn}`).subscribe({
      next: (data) => {
        this.syntheticData.set(data);
        this.loadingSamples.set(false);
      },
      error: (err) => {
        console.error('Error loading synthetic data:', err);
        this.loadingSamples.set(false);
      }
    });
  }

  formatRowCount(value: number): string {
    return `${value} rows`;
  }

  reset(): void {
    this.tableFqn = '';
    this.userEmail = '';
    this.rowCount = 1000;
    this.result.set(null);
    this.errorMsg.set('');
    this.realData.set(null);
    this.syntheticData.set(null);
    this.selectedTab.set(0);
  }
}
