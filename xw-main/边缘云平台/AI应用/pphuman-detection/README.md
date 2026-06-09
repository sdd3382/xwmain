# PPHuman行人检测

基于 PaddleDetection 中的预训练模型：mot_ppyoloe_l_36e_pipeline 开发的行人检测应用。

[PaddleDetection](https://gitee.com/paddlepaddle/PaddleDetection) 是一个基于PaddlePaddle的目标检测端到端开发套件，在提供丰富的模型组件和测试基准的同时，注重端到端的产业落地应用，通过打造产业级特色模型|工具、建设产业应用范例等手段，帮助开发者实现数据准备、模型选型、模型训练、模型部署的全流程打通，快速进行落地应用。

模型下载： https://bj.bcebos.com/v1/paddledet/models/pipeline/mot_ppyoloe_l_36e_pipeline.zip

## 模型开发和部署

- 本模型基于 [ServiceBoot微服务引擎](https://openi.pcl.ac.cn/cubepy/serviceboot) 开发，参见： [《CubeAI模型开发指南》](https://openi.pcl.ac.cn/cubeai-model-zoo/cubeai-model-zoo/src/branch/master/docs/CubeAI模型开发指南.md) 。

- 本模型可发布至 [CubeAI智立方平台](https://openi.pcl.ac.cn/cubeai/cubeai_deploy) 进行共享和部署，参见： [《CubeAI模型发布指南》](https://openi.pcl.ac.cn/cubeai-model-zoo/cubeai-model-zoo/src/branch/master/docs/CubeAI模型发布指南.md) 。

- 本模型还可直接基于git源代码在本机进行部署和运行，参见： [《CubeAI模型独立部署指南》](https://openi.pcl.ac.cn/cubeai-model-zoo/cubeai-model-zoo/src/branch/master/docs/CubeAI模型独立部署指南.md) 或  [CubeAI Docker Builder](https://openi.pcl.ac.cn/cubeai/cubeai-docker-builder) 。

- 更多CubeAI模型样例请参见： [《CubeAI模型示范库》](https://openi.pcl.ac.cn/cubeai-model-zoo/cubeai-model-zoo) 。

- 测试和演示本模型时，如果需要用到视频流媒体服务，其环境搭建可参见： 
    - [《基于rtsp-simple-server和ffmpeg搭建流媒体服务器指南》](https://openi.pcl.ac.cn/cubeai-model-zoo/cubeai-model-zoo/src/branch/master/docs/基于rtsp-simple-server和ffmpeg搭建流媒体服务器.md) 
    - [《基于Nginx和ffmpeg搭建流媒体服务器指南》](https://openi.pcl.ac.cn/cubeai-model-zoo/cubeai-model-zoo/src/branch/master/docs/基于Nginx和ffmpeg搭建流媒体服务器.md) 
   
## API接口

本模型提供了4个API接口：

- API接口1：

    - API端点： /api/data
    
    - HTTP方法： POST
    
    - HTTP请求体：
    
        ```json
        {
            "action": "predict",
            "args": {
                "img": <压缩图像的base64编码字符串（或其Data URL表示）>
            }
        }
        ```

    - HTTP响应体：

        ```json
        {
            "status": "ok"|"err",
            "value": [<results>, <带目标检测标注的base64编码压缩图像URL>]
        }
        ```
  
- API接口2：

    - API端点： /api/data
    
    - HTTP方法： POST
    
    - HTTP请求体：
        
        ```json
        {
            "action": "predict_video",
            "args": {
                "url": <云端视频流媒体URL, 例如： rtmp://localhost/live/ch1>
            }
        }
        ```

    - HTTP响应体：
    
        ```json
        {
            "status": "ok"|"err",
            "value": <(流媒体当前帧图像)带目标检测标注的base64编码压缩图像URL>
        }
        ```
            
- API接口3：

    - API端点： /api/stream/predict
    
    - HTTP方法： POST
    
    - HTTP请求体： <二进制编码的压缩图像字节流>
            
    - HTTP响应体： 同API接口1
            
- API接口4：

    - API端点： /api/file/predict
    
    - HTTP方法： POST
    
    - HTTP请求体： <用于HTTP文件上传的XHR格式请求体>
            
    - HTTP响应体： 同API接口1

