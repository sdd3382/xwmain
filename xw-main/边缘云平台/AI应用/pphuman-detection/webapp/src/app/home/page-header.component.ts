import {Component, OnInit} from '@angular/core';
import {Router} from '@angular/router';

@Component({
    selector: 'app-pageheader',
    templateUrl: './page-header.component.html',
})
export class PageHeaderComponent implements OnInit  {
    constructor(
        private router: Router,
    ) {}

    ngOnInit() {
    }

    gotoHome() {
        window.location.href = '/';
    }

    gotoDemo() {
        window.location.href = '/popen/#/demo';
    }
}
