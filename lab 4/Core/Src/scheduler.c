#include "scheduler.h"
#include "stm32f1xx.h"

#include <stddef.h>

#define SCH_MAX_TASKS 16U

typedef struct sTask
{
  uint64_t DueTick;
  SCH_TaskFunction pTask;
  uint32_t Period;
  uint32_t TaskID;
  struct sTask *Next;
} sTask;

static sTask SCH_tasks_G[SCH_MAX_TASKS];
static sTask *head;
static uint32_t nextTaskID = 1U;
static volatile uint64_t currentTick;

void SCH_Init(void)
{
  for (uint32_t index = 0U; index < SCH_MAX_TASKS; ++index)
  {
    SCH_tasks_G[index] = (sTask){0};
  }
  head = NULL;
  nextTaskID = 1U;
  currentTick = 0U;
}

uint64_t SCH_Get_Tick(void)
{
  uint32_t interruptMask = __get_PRIMASK();
  __disable_irq();
  uint64_t tick = currentTick;
  __set_PRIMASK(interruptMask);
  return tick;
}

static void enqueue(sTask *task)
{
  sTask **link = &head;

  while (*link != NULL && (*link)->DueTick <= task->DueTick)
  {
    link = &(*link)->Next;
  }
  task->Next = *link;
  *link = task;
}

void SCH_Update(void)
{
  ++currentTick;
}

void SCH_Dispatch_Tasks(void)
{
  sTask *task = head;
  if (task == NULL || task->DueTick > SCH_Get_Tick())
  {
    return;
  }

  SCH_TaskFunction function = task->pTask;
  head = task->Next;
  if (task->Period == 0U)
  {
    *task = (sTask){0};
  }
  else
  {
    task->DueTick += task->Period;
    enqueue(task);
  }

  function();
}

uint32_t SCH_Add_Task(SCH_TaskFunction task, uint32_t delay, uint32_t period)
{
  if (task == NULL || nextTaskID == SCH_INVALID_TASK_ID)
  {
    return SCH_INVALID_TASK_ID;
  }

  for (uint32_t index = 0U; index < SCH_MAX_TASKS; ++index)
  {
    sTask *entry = &SCH_tasks_G[index];
    if (entry->pTask == NULL)
    {
      *entry = (sTask){
        .DueTick = SCH_Get_Tick() + delay,
        .pTask = task,
        .Period = period,
        .TaskID = nextTaskID++,
      };
      enqueue(entry);
      return entry->TaskID;
    }
  }

  return SCH_INVALID_TASK_ID;
}

uint8_t SCH_Delete_Task(uint32_t taskID)
{
  sTask **link = &head;
  while (*link != NULL && (*link)->TaskID != taskID)
  {
    link = &(*link)->Next;
  }
  if (*link == NULL)
  {
    return SCH_ERROR;
  }

  sTask *task = *link;
  *link = task->Next;
  *task = (sTask){0};
  return SCH_SUCCESS;
}
