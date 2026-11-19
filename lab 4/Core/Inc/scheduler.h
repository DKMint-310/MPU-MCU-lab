#ifndef SCHEDULER_H
#define SCHEDULER_H

#include <stdint.h>

#define SCH_INVALID_TASK_ID 0U
#define SCH_SUCCESS 0U
#define SCH_ERROR 1U

typedef void (*SCH_TaskFunction)(void);

/* Initialize the task array before starting the timer interrupt. */
void SCH_Init(void);

/* Call once per timer tick from the timer interrupt. */
void SCH_Update(void);

/* Returns elapsed timer ticks since startup. */
uint64_t SCH_Get_Tick(void);

/* Call from main. Runs at most one task, in deadline order. */
void SCH_Dispatch_Tasks(void);

/* Call from main or a task. Times are in ticks, and period 0 runs once.
 * Returns SCH_INVALID_TASK_ID if registration fails. */
uint32_t SCH_Add_Task(SCH_TaskFunction task, uint32_t delay, uint32_t period);

/* Call from main or a task. Returns SCH_ERROR if the ID is no longer queued. */
uint8_t SCH_Delete_Task(uint32_t taskID);

#endif
