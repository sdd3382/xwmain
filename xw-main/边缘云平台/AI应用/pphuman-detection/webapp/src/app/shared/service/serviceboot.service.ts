import { Injectable } from '@angular/core';
import { HttpClient, HttpResponse } from '@angular/common/http';
import { Observable } from 'rxjs';

@Injectable()
export class ServiceBoot {

    url = window.location.protocol + '//' + window.location.host + window.location.pathname  + 'api/data';

    constructor(
        private http: HttpClient,
    ) {}

    access(action, args): Observable<HttpResponse<any>> {
        return this.http.post<any>(this.url, {action, args}, { observe: 'response' });
    }

}
