#include "uart_communication.h"

#include <stdio.h>

#define ACK_TIMEOUT_MS 3000U

typedef enum
{
  WAIT_REQUEST,
  WAIT_ACK
} CommunicationState;

void uart_communication_fsm(LabCommand command, UART_HandleTypeDef *uart,
                            ADC_HandleTypeDef *adc)
{
  static CommunicationState state = WAIT_REQUEST;
  static char response[20];
  static uint16_t responseLength;
  static uint32_t sentAt;

  if (state == WAIT_REQUEST)
  {
    if (command != COMMAND_RST || HAL_ADC_PollForConversion(adc, 10U) != HAL_OK)
    {
      return;
    }

    unsigned long value = HAL_ADC_GetValue(adc);
    int length = snprintf(response, sizeof response, "!ADC=%lu#\r\n", value);
    if (length <= 0 || (size_t)length >= sizeof response)
    {
      return;
    }
    responseLength = (uint16_t)length;
    state = WAIT_ACK;
  }
  else
  {
    if (command == COMMAND_OK)
    {
      state = WAIT_REQUEST;
      return;
    }
    if (HAL_GetTick() - sentAt < ACK_TIMEOUT_MS)
    {
      return;
    }
  }

  /* Keep the same ADC response until the terminal acknowledges it. */
  HAL_UART_Transmit(uart, (const uint8_t *)response, responseLength, 50U);
  sentAt = HAL_GetTick();
}
