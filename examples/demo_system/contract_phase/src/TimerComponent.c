/*
 * Example SWC implementation for TimerComponent.
 *
 * Compiled against the contract-phase RTE header Rte_TimerComponent.h without
 * requiring a generated Rte.c or ECU BSW implementation.
 */

#include <stddef.h>
#include "Rte_TimerComponent.h"

static uint32 tickCounter = 0u;
static boolean isInitialized = FALSE;

void TimerComponent_Init(void)
{
    tickCounter = 0u;
    isInitialized = TRUE;
}

void TimerComponent_Tick(void)
{
    if (isInitialized != FALSE)
    {
        tickCounter++;
    }
}

Std_ReturnType TimerComponent_GetTime(uint32* value)
{
    if (value == NULL)
    {
        return RTE_E_INVALID;
    }

    if (isInitialized == FALSE)
    {
        return RTE_E_FreeRunningTimer_I_E_NOT_INITIALIZED;
    }

    *value = tickCounter;
    return RTE_E_OK;
}

Std_ReturnType TimerComponent_IsTimerElapsed(uint32 startTime, uint32 duration, boolean* result)
{
    if (result == NULL)
    {
        return RTE_E_INVALID;
    }

    if (isInitialized == FALSE)
    {
        return RTE_E_FreeRunningTimer_I_E_NOT_INITIALIZED;
    }

    *result = ((uint32)(tickCounter - startTime) >= duration) ? TRUE : FALSE;
    return RTE_E_OK;
}
