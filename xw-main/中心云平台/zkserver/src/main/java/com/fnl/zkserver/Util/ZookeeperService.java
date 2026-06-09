package com.fnl.zkserver.Util;

import org.apache.zookeeper.*;
import org.apache.zookeeper.data.Stat;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.concurrent.CountDownLatch;


@Service
public class ZookeeperService implements Watcher {

    //zookeeper对象
    private ZooKeeper zookeeper;
    //超市时间
    private static final int SESSION_TIME_OUT = 5000;
    //计数器对象(初始值为1)
    private CountDownLatch countDownLatch = new CountDownLatch(1);

    @Override
    public void process(WatchedEvent event){
        if(event.getState() == Event.KeeperState.SyncConnected){
            System.out.println("连接成功！");
            //计时器对象+1
            countDownLatch.countDown();
        }
    }

    //连接zookeeper地址
    public void connectZookeeper(String host) throws Exception{
        /*
         * host = 地址
         * SESSION_TIME_OUT = 超时关闭时间
         * this = 当前实现的Watcher监听端口
         * */
        zookeeper = new ZooKeeper(host, SESSION_TIME_OUT, this);
        //主线程阻塞，等待连接对象创建成功
        countDownLatch.await();
    }


    /*
     * 创建节点
     * path = /node节点
     * data = data数据
     */
    public String createNode(String path,String data) throws Exception{
        /*
         * path = 地址
         * data.getBytes() = 将数据转换为字节数组格式
         * ZooDefs.Ids.OPEN_ACL_UNSAFE = 设置权限默认anyone
         * CreateMode.PERSISTENT = 创建新式
         * PERSISTENT = 永久节点
         * EPHEMERAL = 临时节点
         * PERSISTENT_SEQUENTIAL = 临时无序列节点
         * EPHEMERAL_SEQUENTIAL = 临时有序节点
         * */
        //返回创建的节点名称
        return this.zookeeper.create(path,data.getBytes(), ZooDefs.Ids.OPEN_ACL_UNSAFE,CreateMode.PERSISTENT);
    }

    /*
     * 获取路径下所有子节点
     * path = /node节点
     */
    public List<String> getChildren(String path) throws KeeperException, InterruptedException{
        /*
         * path = /node节点
         * false = 不启用监视
         * true = 启用监视
         * */
        List<String> children = zookeeper.getChildren(path, false);
        //返回该节点下的所有子节点，返回值类型为list
        return children;
    }

    /*
     * 获取节点的数据
     * path = /node节点
     */
    public String getData(String path) throws KeeperException, InterruptedException{
        /*
         * path = /node节点
         * false = 不启用监视
         * true = 启用监视
         * new Stat() = 括号里面设置参数就获取对应的节点信息
         * */
        byte[] data = zookeeper.getData(path, false, new Stat());
        //判断返回的”[B@2af46afd“是否为空
        if (data == null) {
            //为空就return
            return "";
        }
        //返回经过string处理的值[B@2af46afd，结果为节点的参数（llh）
        return new String(data);
    }

    /*
     * 设置节点信息
     * path = 路径
     * data = 数据
     */
    public Stat setData(String path,String data) throws KeeperException, InterruptedException{
        /*
         * path = /node节点
         * data.getBytes() = 将数据转换为字节数组格式
         * -1 = 代表修改的版本号
         * */
        Stat stat = zookeeper.setData(path, data.getBytes(), -1);
        // 返回获取该节点的值
        return stat;
    }

    /*
     * 删除节点
     * path = /node节点
     */
    public void deleteNode(String path) throws InterruptedException, KeeperException{
        /*
         * path = /node节点
         * -1 = 代表修改的版本号
         * */
        zookeeper.delete(path, -1);
    }

    /*
     * 获取创建时间
     * path = /node节点
     */
    public String getCTime(String path) throws KeeperException, InterruptedException{
        /*
         * path = /node节点
         * false = 不启用监视
         * true = 启用监视
         * */
        //返回的是一个stat对象，stat对象包含的-s的信息
        Stat stat = zookeeper.exists(path, false);
        //返回根据stat信息对象获取创建时间
        return String.valueOf(stat.getCtime());
    }

    /*
     * 获取某个路径下孩子的数量
     * path = /node节点
     */
    public Integer getChildrenNum(String path) throws KeeperException, InterruptedException{
        /*
         * path = /node节点
         * false = 不启用监视
         * true = 启用监视
         * */
        // 返回，一个获取该节点的，所有子字节的，一个list集合，然后点size()方法就可以获取到list长度信息
        return zookeeper.getChildren(path, false).size();
    }

    /*
     * 关闭连接
     * @throws InterruptedException
     */
    public void closeConnection() throws InterruptedException{
        // 判断zookeeper连接对象是否为空，为空就关闭
        if (zookeeper != null) {
            zookeeper.close();
        }
    }
}
