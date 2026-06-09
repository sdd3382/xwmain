import { NgModule, CUSTOM_ELEMENTS_SCHEMA } from '@angular/core';
import { PrimengModule } from '../primeng.module';
import { FileUploadModule } from 'ng2-file-upload';
import { AppSharedModule } from '../shared';
import {PageHeaderComponent} from './page-header.component';
import {HomeComponent} from './home.component';

@NgModule({
    imports: [
        PrimengModule,
        AppSharedModule,
        FileUploadModule,
    ],
    declarations: [
        HomeComponent,
        PageHeaderComponent,
    ],
    entryComponents: [
    ],
    providers: [
    ],
    schemas: [CUSTOM_ELEMENTS_SCHEMA]

})
export class AppHomeModule {}
