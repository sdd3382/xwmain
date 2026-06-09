import requests
import concurrent.futures
import time
import io

# ================= 配置区域 =================
# 目标 API 地址
API_URL = 'http://127.0.0.1:8000/inference/queue/submit/'

# 测试图片路径
IMAGE_PATH = r'D:\xw\xw\边缘云平台\AI应用\pphuman-detection\data\img.png'

# 并发数 (同时发起多少个请求)
MAX_WORKERS = 100
# 总任务数
TOTAL_TASKS = 100

import random

# 权重参数 — 四种策略轮换（与 task_queue.make_decision 一致：b=算力 c=能效 d=负载 否则时延）
STRATEGIES = [
    {'a': '0', 'b': '1', 'c': '0', 'd': '0', '_name': '算力优先', 'destination': 'dep-edge1'},
    {'a': '1', 'b': '0', 'c': '0', 'd': '0', '_name': '时延优先', 'destination': 'dep-edge1'},
    {'a': '0', 'b': '0', 'c': '1', 'd': '0', '_name': '能效优先', 'destination': 'dep-edge1'},
    {'a': '0', 'b': '0', 'c': '0', 'd': '1', '_name': '负载优先', 'destination': 'dep-edge1'},
]
# ============================================

def load_test_image():
    """从磁盘读取真实测试图片"""
    with open(IMAGE_PATH, 'rb') as f:
        return f.read()

def submit_task(task_index, image_data):
    """发送单次推理请求，随机选择一种调度策略"""
    strategy = random.choice(STRATEGIES)
    payload = {k: v for k, v in strategy.items() if k != '_name'}
    
    files = {
        'image': ('test_image_%d.jpg' % task_index, image_data, 'image/jpeg')
    }
    
    # 增加启动抖动 (Jitter)，防止 100 个线程瞬间撞击导致 Connection Reset
    time.sleep(random.uniform(0, 2))
    
    start_time = time.time()
    try:
        response = requests.post(API_URL, data=payload, files=files, timeout=180)
        elapsed = time.time() - start_time
        
        if response.status_code in [200, 202]:
            return True, task_index, elapsed, f"[{strategy['_name']}] {response.json()}"
        else:
            return False, task_index, elapsed, f"[{strategy['_name']}] HTTP {response.status_code}: {response.text}"
            
    except Exception as e:
        elapsed = time.time() - start_time
        return False, task_index, elapsed, f"[{strategy['_name']}] {str(e)}"

def run_stress_test():
    print(f"[{time.strftime('%H:%M:%S')}] 正在加载测试图片: {IMAGE_PATH}")
    image_data = load_test_image()
    
    print(f"[{time.strftime('%H:%M:%S')}] 开始执行压测...")
    print(f"目标接口: {API_URL}")
    print(f"总任务数: {TOTAL_TASKS}")
    print(f"并发线程: {MAX_WORKERS}")
    print("-" * 50)
    
    success_count = 0
    fail_count = 0
    total_time = 0
    
    overall_start = time.time()
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        # 提交所有任务
        futures = {executor.submit(submit_task, i, image_data): i for i in range(1, TOTAL_TASKS + 1)}
        
        # 处理结果
        for future in concurrent.futures.as_completed(futures):
            task_index = futures[future]
            try:
                success, tid, elapsed, result = future.result()
                total_time += elapsed
                if success:
                    success_count += 1
                    status_text = "成功"
                else:
                    fail_count += 1
                    status_text = "失败"
                    
                print(f"任务 {tid:03d} | 耗时: {elapsed:.2f}s | 状态: {status_text} | 详情: {result}")
                
            except Exception as exc:
                fail_count += 1
                print(f"任务 {task_index:03d} 发生异常: {exc}")

    overall_elapsed = time.time() - overall_start
    
    print("-" * 50)
    print("压测执行完毕！")
    print(f"总耗时: {overall_elapsed:.2f} 秒")
    if success_count > 0:
        print(f"平均单个请求耗时: {(total_time / TOTAL_TASKS):.2f} 秒")
    print(f"成功次数: {success_count} / {TOTAL_TASKS}")
    print(f"失败次数: {fail_count} / {TOTAL_TASKS}")

if __name__ == '__main__':
    run_stress_test()
