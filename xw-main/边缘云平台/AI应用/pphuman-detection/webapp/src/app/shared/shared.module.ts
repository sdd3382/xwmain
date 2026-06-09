import { NgModule, CUSTOM_ELEMENTS_SCHEMA } from '@angular/core';
import { DatePipe } from '@angular/common';
import { PrimengModule} from '../primeng.module';
import { FileUploadModule } from 'ng2-file-upload';
import { HtmlPipe } from './pipe/html-pipe';
import { ServiceBoot } from './service/serviceboot.service';
import { FileSelector } from './service/file_selector.service';

@NgModule({
    imports: [
        PrimengModule,
        FileUploadModule,
    ],
    declarations: [
        HtmlPipe,
    ],
    entryComponents: [
    ],
    providers: [
        DatePipe,
        ServiceBoot,
    ],
    exports: [
        DatePipe,
        HtmlPipe,
    ],
    schemas: [CUSTOM_ELEMENTS_SCHEMA]

})
export class AppSharedModule {
}
