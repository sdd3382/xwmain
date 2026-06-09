package com.fnl.zkserver.Util;


//获取对应值的下标
public class getIndex {
    public static int getIndex(double[] arr, double target){
        int index = 0;
        for(int i = 0; i < arr.length; i ++){
            if(arr[i] == target){
                index = i;
                break;
            }
        }
        return index;
    }
    public static int GetIndex(int[] arr, int target){
        int index = 0;
        for(int i = 0; i < arr.length; i ++){
            if(arr[i] == target){
                index = i;
                break;
            }
        }
        return index;
    }
}
