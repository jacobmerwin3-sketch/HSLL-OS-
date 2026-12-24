#ifndef HSLL_MOCK_ABI_H
#define HSLL_MOCK_ABI_H
#include "hsll_controller.h"
typedef struct hsll_mock_abi {
 hsll_clock_t now; uint32_t permissions; hsll_optical_t optical;
 hsll_status_t fail_clock,fail_permission,fail_open,fail_close,fail_camera,fail_write;
 uint32_t opens,closes,camera_calls,writes; hsll_record_t last_written; hsll_session_t next_session; uint32_t partial_open;
} hsll_mock_abi_t;
void hsll_mock_init(hsll_mock_abi_t*);
const hsll_abi_ops_t *hsll_mock_ops(void);
#endif
