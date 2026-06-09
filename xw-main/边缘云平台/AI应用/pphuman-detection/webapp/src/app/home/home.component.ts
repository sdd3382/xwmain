import {Component, OnInit} from '@angular/core';
import {ServiceBoot, FileSelector} from '../shared';

@Component({
    templateUrl: './home.component.html',
})
export class HomeComponent implements OnInit {
    sources = [
        {label: '本地图片', value: 'picture'},
        {label: '本地视频', value: 'localVideo'},
        {label: '云流媒体', value: 'streaming'},
    ];
    selectedSource = 'picture';

    fileSelector = new FileSelector(this);
    inputImgUrl: string;
    outputImgUrl: string;
    localVideoUrl: string;
    streamingUrl = 'rtsp://localhost:8554/stream';
    results: string[];
    sending = false;
    playingLocalVideo = false;
    playingStreaming = false;
    error = '';

    constructor(
        private serviceBoot: ServiceBoot,
    ) {
    }

    ngOnInit(): void {
    }

    onFileSelected(): void {
        this.error = '';
        if (this.selectedSource === 'picture') {
            this.inputImgUrl = this.fileSelector.imgDataUrl;
            this.outputImgUrl = this.inputImgUrl;
            this.predict();
        } else if (this.selectedSource === 'localVideo') {
            this.localVideoUrl = this.fileSelector.imgDataUrl;
            this.playingLocalVideo = false;
            setTimeout(() => {
                this.playingLocalVideo = true;
                this.snapshot();
            }, 1000);
        }
    }

    predict(): void {
        this.results = [];
        this.sending = true;
        this.serviceBoot.access('predict', {
            img: this.inputImgUrl,
        }).subscribe(
            (res) => {
                if (res.body.status === 'ok') {
                    this.results = res.body.value[0];
                    this.outputImgUrl = res.body.value[1];
                } else {
                    this.error = res.body.value;
                }
                this.sending = false;
                // 这里使用“this.playingLocalVideo”而不是“this.selectedSource”来判断，是为了防止在切换视频源后同时出现多个predict流。
                if (this.playingLocalVideo) {
                    this.snapshot();
                }
                if (!this.inputImgUrl) {  // 如果在预测过程中切换了数据源
                    this.results = [];
                    this.outputImgUrl = '';
                }
            }, (err) => {
                this.error = '网络或服务器故障！';
                this.sending = false;
                this.playingLocalVideo = false;
            }
        );
    }

    snapshot(): void {
        const video = document.querySelector('video');
        const canvas = document.querySelector('canvas');
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;

        const context = canvas.getContext('2d');
        context.drawImage(video, 0, 0, canvas.width, canvas.height);

        this.inputImgUrl = canvas.toDataURL('image/png');
        if (this.inputImgUrl.length < 10) {
            this.error = '视频无法播放！';
            return;
        }
        this.predict();
    }

    playLocalVideo(event): void {
        event.toElement.play();
    }

    onSourceChange(): void {
        this.inputImgUrl = '';
        this.outputImgUrl = '';
        this.localVideoUrl = '';
        this.results = [];
        this.playingLocalVideo = false;
        this.playingStreaming = false;
        this.error = '';
        this.sending = false;
    }

    playStreaming(): void {
        this.error = '';
        this.sending = true;
        this.serviceBoot.access('predict_video', {
            url: this.streamingUrl,
        }).subscribe(
            (res) => {
                if (res.body.status === 'ok') {
                    this.outputImgUrl = res.body.value;
                } else {
                    this.error = res.body.value;
                    this.playingStreaming = false;
                }
                this.sending = false;

                if (this.playingStreaming) {
                    this.playStreaming();
                }

                if (this.selectedSource !== 'streaming') {  // 如果在预测过程中切换了数据源
                    this.outputImgUrl = '';
                }
            }, (err) => {
                this.error = '网络或服务器故障！';
                this.sending = false;
                this.playingStreaming = false;
            }
        );
    }

}
