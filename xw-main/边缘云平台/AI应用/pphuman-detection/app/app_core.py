# -*- coding: utf-8 -*-
import base64
import os
import time
import detect


class AppCore(object):
    def __init__(self):
        # self.model_predict = ModelPredict()
        return

    def predict(self, img):
        return detect.main(img)

    def save_result(self,
                    task_id='unknown',
                    source_node='unknown',
                    destination_node='',
                    processing_node='',
                    result='',
                    timestamp=None,
                    ext='jpg'):
        """
        Save forwarded inference image to local disk.
        Expected to be called via /api/data with action=save_result.
        """
        if not result:
            return {'status': 'err', 'value': 'empty result'}

        base64_image = result
        if isinstance(base64_image, str) and ',' in base64_image and base64_image.startswith('data:'):
            base64_image = base64_image.split(',', 1)[1]

        # Fix missing padding in some base64 payloads.
        if isinstance(base64_image, str):
            pad = len(base64_image) % 4
            if pad:
                base64_image += '=' * (4 - pad)

        try:
            img_data = base64.b64decode(base64_image)
        except Exception as e:
            return {'status': 'err', 'value': f'base64 decode failed: {e}'}

        save_dir = os.path.join(os.getcwd(), 'uploads', 'destination_saved_results')
        os.makedirs(save_dir, exist_ok=True)

        safe_ext = (ext or 'jpg').strip('.').lower()
        if not safe_ext:
            safe_ext = 'jpg'

        ts = int(timestamp or time.time())
        filename = (
            f"task_{task_id}"
            f"_from_{source_node}"
            f"_to_{destination_node or 'unknown'}"
            f"_via_{processing_node or 'unknown'}"
            f"_{ts}.{safe_ext}"
        )
        filepath = os.path.join(save_dir, filename)
        try:
            with open(filepath, 'wb') as f:
                f.write(img_data)
        except Exception as e:
            return {'status': 'err', 'value': f'write file failed: {e}'}

        return {'status': 'ok', 'value': {'path': filepath, 'size': len(img_data)}}
    # def predict_video(self, url):
    #     return self.model_predict.predict_video(url)


if __name__ == '__main__':
    import os
    os.chdir('..')

    app_core = AppCore()
    with open('demo_data/human.jpg', 'rb') as data:
        image = data.read()
    base64 = app_core.predict((image))
    print(base64)
    # boxes, img_url = app_core.predict('demo_data/human.jpg')
    #
    # print('结果： {}'.format(boxes))
    # from cubetools import image_tools
    # img = image_tools.url2pil(img_url)
    # img.show()
