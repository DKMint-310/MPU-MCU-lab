#ifndef UART_COMMUNICATION_H
#define UART_COMMUNICATION_H

#include "command_parser.h"
#include "stm32f1xx_hal.h"

void uart_communication_fsm(LabCommand command, UART_HandleTypeDef *uart,
                            ADC_HandleTypeDef *adc);

#endif
