package com.fnl.zkserver.load;

import com.fnl.zkserver.Mapper.IP;
import com.fnl.zkserver.service.impl.ZkService;
import org.apache.curator.RetryPolicy;
import org.apache.curator.framework.CuratorFramework;
import org.apache.curator.framework.CuratorFrameworkFactory;
import org.apache.curator.retry.ExponentialBackoffRetry;
import org.apache.poi.xssf.usermodel.XSSFCell;
import org.apache.poi.xssf.usermodel.XSSFRow;
import org.apache.poi.xssf.usermodel.XSSFSheet;
import org.apache.poi.xssf.usermodel.XSSFWorkbook;

import java.io.File;
import java.io.FileInputStream;
import java.io.FileNotFoundException;
import java.io.FileOutputStream;
import java.io.IOException;
import java.util.Map;

public class WriteCPU {
    public static final String CPU_MEM_SHELL = "top -b -n 1";
    public static final String[] COMMANDS = {CPU_MEM_SHELL};
    public static final String LINE_SEPARATOR = System.getProperty("line.separator");
    static String ip = null;
    public static CuratorFramework client;

    public static void getip(int node){
        Object value = IP.IP().get("node" + (node + 4));
        if (value == null) {
            ip = null;
            return;
        }
        ip = value.toString();
    }

    private static String sshUser() {
        String env = System.getenv("SSH_USER");
        if (env != null && !env.trim().isEmpty()) {
            return env.trim();
        }
        return "lsy";
    }

    private static String sshPass() {
        String env = System.getenv("SSH_PASS");
        if (env != null && !env.trim().isEmpty()) {
            return env.trim();
        }
        return "lsy123";
    }

    private static String cpuXlsxPath() {
        String env = System.getenv("CPU_XLSX_PATH");
        if (env != null && !env.trim().isEmpty()) {
            return env.trim();
        }
        return System.getProperty("user.home") + "/zkserver/cpu.xlsx";
    }

    private static XSSFWorkbook openOrCreateWorkbook(String path) throws IOException {
        File file = new File(path);
        File parent = file.getParentFile();
        if (parent != null && !parent.exists()) {
            parent.mkdirs();
        }
        if (file.exists()) {
            return new XSSFWorkbook(new FileInputStream(file));
        }
        XSSFWorkbook workbook = new XSSFWorkbook();
        workbook.createSheet("cpu");
        try (FileOutputStream outputStream = new FileOutputStream(file)) {
            workbook.write(outputStream);
        }
        return workbook;
    }

    private static String zkConnectString(String fallbackHost) {
        String env = System.getenv("ZK_ADDR");
        if (env == null || env.trim().isEmpty()) {
            env = System.getenv("ZK_CONNECT");
        }
        String connect = (env == null || env.trim().isEmpty()) ? fallbackHost : env.trim();
        if (!connect.contains(":")) {
            connect = connect + ":2181";
        }
        return connect;
    }

    public static void testConnect(String url) {
        RetryPolicy retryPolicy = new ExponentialBackoffRetry(30000, 10);
        client = CuratorFrameworkFactory.builder()
                .connectString(zkConnectString(url))
                .sessionTimeoutMs(60 * 1000)
                .connectionTimeoutMs(15 * 1000)
                .retryPolicy(retryPolicy)
                .build();
        client.start();
    }

    public static void testCreate(String url) throws Exception {
        ZkService.StringHandling sh = new ZkService.StringHandling();
        LinuxStateForShell s = new LinuxStateForShell();
        Map<String, String> result1 = s.runDistanceShell(COMMANDS, sshUser(), sshPass(), url, 22);
        String cpu = sh.processString(ZkService.disposeResultMessage(result1));
        client.create().forPath("/cpu", cpu.getBytes());
    }

    public static void testDelete() throws Exception {
        client.delete().forPath("/cpu");
    }

    public static double testGet() throws Exception {
        byte[] data = client.getData().forPath("/cpu");
        return Double.valueOf(new String(data));
    }

    public static void testSet(String url) throws Exception {
        ZkService.StringHandling sh = new ZkService.StringHandling();
        LinuxStateForShell s = new LinuxStateForShell();
        Map<String, String> result1 = s.runDistanceShell(COMMANDS, sshUser(), sshPass(), url, 22);
        String cpu = sh.processString(ZkService.disposeResultMessage(result1));
        client.setData().forPath("/cpu", cpu.getBytes());
    }

    public static void close() {
        if (client != null) {
            client.close();
        }
    }

    public static double getcpu(int node){
        double cpu = 0;
        getip(node);
        if (ip == null || ip.trim().isEmpty()) {
            return cpu;
        }
        testConnect(ip);
        try {
            testSet(ip);
            cpu = testGet();
            close();
        } catch (Exception e) {
            e.printStackTrace();
        }
        return cpu;
    }

    public static void writeCPU() {
        for (int i = 0; i < 5; i++) {
            double cpu = getcpu(i);
            XSSFWorkbook xssfWorkbook2 = new XSSFWorkbook();
            try {
                xssfWorkbook2 = openOrCreateWorkbook(cpuXlsxPath());
            } catch (IOException e) {
                e.printStackTrace();
            }
            XSSFSheet sheet2 = xssfWorkbook2.getSheetAt(0);
            if (sheet2 == null) {
                sheet2 = xssfWorkbook2.createSheet("cpu");
            }
            XSSFRow row = sheet2.createRow(i);
            XSSFCell cell = row.createCell(0);
            cell.setCellValue(cpu);
            try {
                FileOutputStream outputStream = new FileOutputStream(cpuXlsxPath());
                xssfWorkbook2.write(outputStream);
                xssfWorkbook2.close();
            } catch (IOException e) {
                e.printStackTrace();
            }
        }
    }

    public static double getCPU(int node){
        double cpu = 0;
        XSSFWorkbook xssfWorkbook1 = null;
        try {
            xssfWorkbook1 = openOrCreateWorkbook(cpuXlsxPath());
            if (xssfWorkbook1.getNumberOfSheets() <= 0) {
                return cpu;
            }
            XSSFSheet sheet1 = xssfWorkbook1.getSheetAt(0);
            if (sheet1 == null) {
                return cpu;
            }
            XSSFRow row = sheet1.getRow(node);
            if (row == null || row.getCell(0) == null) {
                return cpu;
            }
            XSSFCell cell = row.getCell(0);
            try {
                return cell.getNumericCellValue();
            } catch (IllegalStateException ignored) {
                // 兼容旧文件中 cell 为字符串的情况
                try {
                    return Double.parseDouble(cell.toString());
                } catch (NumberFormatException ignored2) {
                    return cpu;
                }
            }
        } catch (IOException e) {
            // 读取/创建 cpu.xlsx 失败：不影响调度，按 0 处理
            return cpu;
        } finally {
            if (xssfWorkbook1 != null) {
                try {
                    xssfWorkbook1.close();
                } catch (IOException ignored) {
                }
            }
        }
    }
}
