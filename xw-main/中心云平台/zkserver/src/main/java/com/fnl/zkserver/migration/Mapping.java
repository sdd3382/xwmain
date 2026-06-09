package com.fnl.zkserver.migration;

public class Mapping {
    private Mapping() {
    }

    public static int[] mapping(double[] candidates,int dimensions){
        int[] candidates_Int=new int[dimensions];

        for (int i = 0; i < dimensions; i++) {
            if(0<=candidates[i]&&candidates[i]<1){
                candidates_Int[i]=0;
            }else if (1<=candidates[i]&&candidates[i]<2){
                candidates_Int[i]=1;
            }else if (2<=candidates[i]&&candidates[i]<3){
                candidates_Int[i]=2;
            }else if (3<=candidates[i]&&candidates[i]<4){
                candidates_Int[i]=3;
            }else if (4<=candidates[i]&&candidates[i]<5){
                candidates_Int[i]=4;
            }else if (5<=candidates[i]&&candidates[i]<6){
                candidates_Int[i]=5;
            }else if (6<=candidates[i]&&candidates[i]<7){
                candidates_Int[i]=6;
            }else if (7<=candidates[i]&&candidates[i]<8){
                candidates_Int[i]=7;
            }else if (8<=candidates[i]&&candidates[i]<9){
                candidates_Int[i]=8;
            }else if (9<=candidates[i]&&candidates[i]<10){
                candidates_Int[i]=9;
            }
        }

        return candidates_Int;
    }
}
