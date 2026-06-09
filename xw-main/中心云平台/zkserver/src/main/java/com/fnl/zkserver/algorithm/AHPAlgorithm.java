package com.fnl.zkserver.algorithm;

import org.apache.commons.math3.linear.Array2DRowRealMatrix;
import org.apache.commons.math3.linear.EigenDecomposition;
import org.apache.poi.ss.usermodel.*;
import org.apache.poi.xssf.usermodel.XSSFWorkbook;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.util.Arrays;
import java.util.Random;

public class AHPAlgorithm {
    public static double[] get() {
        double[] h_w = new double[4];
        try {
            // 生成数据
            int num_rows = 10;
            Random random = new Random();
            double[][] data = new double[num_rows][4];
            for (int i = 0; i < num_rows; i++) {
                double[] row = random.doubles(4).toArray();
                double sum = 0;
                for (double value : row) {
                    sum += value;
                }
                for (int j = 0; j < row.length; j++) {
                    row[j] = row[j] / sum;
                }
                data[i] = row;
            }

            // 将数据限制在0.2到0.3之间
            for (int i = 0; i < data.length; i++) {
                for (int j = 0; j < data[i].length; j++) {
                    data[i][j] = Math.max(0.2, Math.min(0.3, data[i][j]));
                }
            }

            // 创建Workbook和Sheet对象
            Workbook workbook = new XSSFWorkbook();
            Sheet sheet = workbook.createSheet("Sheet1");

            // 写入数据
            for (int i = 0; i < data.length; i++) {
                Row row = sheet.createRow(i);
                for (int j = 0; j < data[i].length; j++) {
                    Cell cell = row.createCell(j);
                    cell.setCellValue(data[i][j]);
                }
            }

            // 保存到Excel文件
            FileOutputStream fileOutputStream = new FileOutputStream("history_weight.xlsx");
            workbook.write(fileOutputStream);
            fileOutputStream.close();

            System.out.println("数据已保存到 history_weight.xlsx 文件中");

            int delete = 2;
            int increase = 12;

            // 读取Excel数据
            Workbook workbook2 = WorkbookFactory.create(new FileInputStream("history_weight.xlsx"));
            Sheet sheet2 = workbook2.getSheetAt(0);

            // 定义权重
            int n = sheet2.getLastRowNum() + 1;
            double[] weights = new double[n];
            for (int i = 0; i < n; i++) {
                weights[i] = (n - i) / (double) n;
            }

            // 归一化权重
            double total_weight = 0;
            for (double weight : weights) {
                total_weight += weight;
            }
            double[] normalized_weights = new double[n];
            for (int i = 0; i < n; i++) {
                normalized_weights[i] = weights[i] / total_weight;
            }

            // 选择要计算的列
            int[] columns_to_calculate = new int[]{0, 1, 2, 3};

            // 计算综合值
            for (int i = 0; i < columns_to_calculate.length; i++) {
                double result = 0;
                for (int j = 0; j < n; j++) {
                    Row row = sheet2.getRow(j);
                    if (row != null) {
                        Cell cell = row.getCell(columns_to_calculate[i]);
                        if (cell != null) {
                            result += cell.getNumericCellValue() * normalized_weights[j];
                        }
                    }
                }
                h_w[i] = result;
            }

            // 历史权重
            for (double weight : h_w) {
                System.out.println(weight);
            }

            // 构建判断矩阵
            double[][] judgment_matrix = new double[columns_to_calculate.length][columns_to_calculate.length];
            for (int i = 0; i < columns_to_calculate.length; i++) {
                for (int j = 0; j < columns_to_calculate.length; j++) {
                    judgment_matrix[i][j] = h_w[i] / h_w[j];
                }
            }

            System.out.println("判断矩阵:");
            for (double[] row : judgment_matrix) {
                for (double value : row) {
                    System.out.print(value + " ");
                }
                System.out.println();
            }

            // 将大于1的元素均匀分布在1到9之间
            double[][] scaled_matrix = new double[columns_to_calculate.length][columns_to_calculate.length];
            double max = Arrays.stream(judgment_matrix) // 找到矩阵中的最大值
                    .flatMapToDouble(Arrays::stream)
                    .max()
                    .orElse(Double.MIN_VALUE);
            for (int i = 0; i < columns_to_calculate.length; i++) {
                for (int j = 0; j < columns_to_calculate.length; j++) {
                    if (judgment_matrix[i][j] > 1) {
                        scaled_matrix[i][j] = 1 + (judgment_matrix[i][j] - 1) / (max - 1) * 8;
                    } else {
                        scaled_matrix[i][j] = judgment_matrix[i][j];
                    }
                }
            }

            // 对小于1的元素进行处理，使其等于其对角线对称元素的倒数
            double[][] processed_matrix = new double[columns_to_calculate.length][columns_to_calculate.length];
            for (int i = 0; i < columns_to_calculate.length; i++) {
                for (int j = 0; j < columns_to_calculate.length; j++) {
                    if (scaled_matrix[i][j] < 1) {
                        processed_matrix[i][j] = 1 / scaled_matrix[j][i];
                    } else {
                        processed_matrix[i][j] = scaled_matrix[i][j];
                    }
                }
            }

            for (double[] row : processed_matrix) {
                for (double value : row) {
                    System.out.printf("%.2f ", value);
                }
                System.out.println();
            }

            // 计算权重向量
            double[][] p_w = new double[columns_to_calculate.length][columns_to_calculate.length];
            for (int i = 0; i < columns_to_calculate.length; i++) {
                double sum = 0;
                for (int j = 0; j < columns_to_calculate.length; j++) {
                    sum += processed_matrix[j][i];
                }
                for (int j = 0; j < columns_to_calculate.length; j++) {
                    p_w[j][i] = processed_matrix[j][i] / sum;
                }
            }

            // 计算最大特征值和一致性指标CR
            double[] eigenvalues = new EigenDecomposition(new Array2DRowRealMatrix(processed_matrix)).getRealEigenvalues();
            double eigenvalue = Arrays.stream(eigenvalues).max().orElse(Double.MIN_VALUE);
            double CI = (eigenvalue - columns_to_calculate.length) / (columns_to_calculate.length - 1);
            double[] RI = new double[]{0, 0, 0.58, 0.9, 1.12, 1.24, 1.32, 1.41, 1.45, 1.49};
            double CR = CI / RI[columns_to_calculate.length - 1];

            // 输出一致性指标CR
            System.out.println("一致性指标CR: " + CR);

            // 如果一致性比例CR小于0.1，则通过一致性校验
            if (CR < 0.1) {
                // 计算特征向量
                double[] n_w = new double[columns_to_calculate.length];
                System.arraycopy(eigenvalues, 0, n_w, 0, columns_to_calculate.length);
                org.apache.commons.math3.util.MathArrays.scaleInPlace(1.0 / Arrays.stream(n_w).sum(), n_w);
                System.out.print("通过一致性校验，权值为: ");
                for (double weight : n_w) {
                    System.out.printf("%.2f ", weight);
                }
                System.out.println();

                // 删除第一行数据
                sheet2.shiftRows(1, sheet2.getLastRowNum(), -1);
                // 更新excel中的历史数据
                Row row = sheet2.createRow(sheet2.getLastRowNum() + 1);
                for (int i = 0; i < columns_to_calculate.length; i++) {
                    Cell cell = row.createCell(i);
                    cell.setCellValue(n_w[i]);
                }
                FileOutputStream fileOutputStream2 = new FileOutputStream("history_data.xlsx");
                workbook2.write(fileOutputStream2);
                fileOutputStream2.close();
                delete++;
                increase++;
            } else {
                System.out.println("未通过一致性校验，需要重新调整判断矩阵");
            }

        } catch (IOException e) {
            e.printStackTrace();

        }
        return h_w;
    }
}
