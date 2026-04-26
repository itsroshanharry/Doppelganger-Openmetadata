import { Component } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { CloneRequestComponent } from './clone-request/clone-request.component';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [RouterOutlet, CloneRequestComponent],
  templateUrl: './app.component.html',
  styleUrl: './app.component.scss'
})
export class AppComponent {
  title = 'Project Doppelgänger';
}
