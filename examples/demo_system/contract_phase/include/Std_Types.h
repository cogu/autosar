#ifndef STD_TYPES_H
#define STD_TYPES_H

#include "Platform_Types.h"

#ifdef __cplusplus
extern "C"
{
#endif

#ifndef STATUSTYPEDEFINED
#define STATUSTYPEDEFINED
#define E_OK 0x00u
typedef unsigned char StatusType; // OSEK compliance
#endif
#define E_NOT_OK 0x01u

#define STD_HIGH 0x01u
#define STD_LOW 0x00u

#define STD_ACTIVE 0x01u
#define STD_IDLE 0x00u

#define STD_ON 0x01u
#define STD_OFF 0x00u

#ifndef NULL_PTR
#define NULL_PTR ((void *)0)
#endif

typedef uint8 Std_ReturnType;

typedef struct
{
    uint16 vendorID;
    uint16 moduleID;
    uint8 sw_major_version;
    uint8 sw_minor_version;
    uint8 sw_patch_version;
} Std_VersionInfoType;

typedef uint8 Std_TransformerErrorCode;
typedef uint8 Std_TransformerClass;
#define STD_TRANSFORMER_UNSPECIFIED 0x00u
#define STD_TRANSFORMER_SERIALIZER 0x01u
#define STD_TRANSFORMER_SAFETY 0x02u
#define STD_TRANSFORMER_SECURITY 0x03u
#define STD_TRANSFORMER_CUSTOM 0xFFu

typedef struct
{
    Std_TransformerErrorCode errorCode;
    Std_TransformerClass transformerClass;
} Std_TransformerError;

typedef uint8 Std_TransformerForwardCode;
#define E_SAFETY_INVALID_REP 0x01u
#define E_SAFETY_INVALID_SEQ 0x02u
#define E_SAFETY_INVALID_CRC 0x03u

typedef uint8 Std_MessageTypeType;
#define STD_MESSAGETYPE_REQUEST 0x00u
#define STD_MESSAGETYPE_RESPONSE 0x01u

typedef uint8 Std_MessageResultType;
#define STD_MESSAGERESULT_OK 0x00u
#define STD_MESSAGERESULT_ERROR 0x01u

#ifdef __cplusplus
}
#endif // extern "C"

#endif // STD_TYPES_H
