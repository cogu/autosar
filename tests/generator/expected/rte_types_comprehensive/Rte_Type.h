#ifndef RTE_TYPE_H_
#define RTE_TYPE_H_

/***********************************
*             INCLUDES             *
************************************/
#include "Rte.h"
#include "Platform_Types.h"

#ifdef __cplusplus
extern "C" {
#endif

/***********************************
*     CONSTANTS AND DATA TYPES     *
************************************/

typedef struct Rte_struct_DataSet DataSet;
typedef struct Rte_struct_NodeA NodeA;
typedef uint8 ArrArrD[15][10];
struct Rte_struct_DataSet
{
    uint32 data1;
    uint8 data2;
    DataSet* dataSetPtr;
    struct
    {
        uint8 sub1;
        uint8 sub2;
    } substruct;
    uint16 samples[4];
};
typedef const DataSet* ConstDataSetPtr;
typedef unsigned char MyUint8OfVendorNil;
struct Rte_struct_NodeB
{
    NodeA* aPtr;
};
typedef struct Rte_struct_NodeB NodeB;
struct Rte_struct_NodeA
{
    NodeB* bPtr;
};
union Rte_union_UnionFoo
{
    unsigned short TheWord;
    struct
    {
        unsigned char FirstByte;
        unsigned char SecondByte;
    } TheBytes;
};
typedef union Rte_union_UnionFoo UnionFoo;
typedef uint32 Rte_PimType_MySwc_CounterType;
typedef struct
{
    uint16 clientId;
    uint16 sequenceCounter;
} Rte_Cs_TransactionHandleType;

#ifdef __cplusplus
}
#endif // extern "C"

#endif // RTE_TYPE_H_
