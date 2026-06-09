import {FileUploader} from 'ng2-file-upload';
import {FileItem} from 'ng2-file-upload/file-upload/file-item.class';

export class FileSelector {
    owner: any;
    servicebootAction: string;

    fileReader: FileReader;
    fileUploader: FileUploader;
    fileItem: FileItem;
    urlPrefix = window.location.protocol + '//' + window.location.host + window.location.pathname  + 'api/file/';

    imgDataUrl = '';
    result: any;

    constructor(
        owner: any,
        servicebootAction = 'predict',
    ) {
        this.owner = owner;
        this.servicebootAction = servicebootAction;

        this.fileReader = new FileReader();
        this.fileUploader = new FileUploader({
            url: this.urlPrefix + this.servicebootAction,
            method: 'POST',
            itemAlias: this.servicebootAction,
        });

        this.fileUploader.onAfterAddingFile = (fileItem) => {
            if (this.fileUploader.queue.length > 1) {
                this.fileUploader.queue[0].remove();
            }

            this.fileItem = fileItem;
            this.readImgFile(fileItem._file);
        };
    }

    readImgFile(file: File): void {
        this.fileReader.readAsDataURL(file);
        this.fileReader.onload = () => {
            this.imgDataUrl = this.fileReader.result as string;
            if (this.owner.onFileSelected) {
                this.owner.onFileSelected();
            }
        };
    }

    uploadFile(): void {
        this.fileItem.onSuccess = (response, status, headers) => {
            if (status === 200) {
                this.result = JSON.parse(response);
            } else {
                this.result = {
                    status: 'err',
                    value: response + '',
                };
            }
            if (this.owner.onFileUploaded) {
                this.owner.onFileUploaded();
            }
        };

        this.fileItem.onError = (response, status, headers) => {
            this.result = {
                status: 'err',
                value: '网络或服务器故障',
            };
            if (this.owner.onFileUploaded) {
                this.owner.onFileUploaded();
            }
        };

        this.fileItem.upload();
    }

}
