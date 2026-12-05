#include "command_parser.h"

#include <string.h>

LabCommand command_parser_fsm(uint8_t byte)
{
  static char command[3];
  static uint8_t length;
  static uint8_t reading;

  if (byte == '!')
  {
    length = 0U;
    reading = 1U;
  }
  else if (reading && byte == '#')
  {
    reading = 0U;
    if (length == 3U && memcmp(command, "RST", 3U) == 0)
    {
      return COMMAND_RST;
    }
    if (length == 2U && memcmp(command, "OK", 2U) == 0)
    {
      return COMMAND_OK;
    }
  }
  else if (reading)
  {
    if (length < sizeof command)
    {
      command[length++] = (char)byte;
    }
    else
    {
      reading = 0U;
    }
  }

  return COMMAND_NONE;
}
