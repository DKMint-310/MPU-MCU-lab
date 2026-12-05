#ifndef COMMAND_PARSER_H
#define COMMAND_PARSER_H

#include <stdint.h>

typedef enum
{
  COMMAND_NONE,
  COMMAND_RST,
  COMMAND_OK
} LabCommand;

LabCommand command_parser_fsm(uint8_t byte);

#endif
