import {Route, Routes} from '@angular/router';
import {HomeComponent} from './home.component';

const homeRoute: Route = {
    path: '',
    component: HomeComponent,
    data: {
        pageTitle: 'CubeAI ★ 智立方',
    },
};

export const homeRoutes: Routes = [
    homeRoute,
];
