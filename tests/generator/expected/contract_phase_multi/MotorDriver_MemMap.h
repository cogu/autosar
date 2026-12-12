// Minimal standalone AUTOSAR MemMap stub for MotorDriver
#ifdef MotorDriver_START_SEC_FAST_CODE
#undef MotorDriver_START_SEC_FAST_CODE
#elif defined(MotorDriver_STOP_SEC_FAST_CODE)
#undef MotorDriver_STOP_SEC_FAST_CODE
#elif defined(MotorDriver_START_SEC_CODE)
#undef MotorDriver_START_SEC_CODE
#elif defined(MotorDriver_STOP_SEC_CODE)
#undef MotorDriver_STOP_SEC_CODE
#else
#error MotorDriver_MemMap.h: unknown memory mapping section
#endif
