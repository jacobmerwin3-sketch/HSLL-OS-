#ifndef HSLL_CONTROLLER_H
#define HSLL_CONTROLLER_H
#include "hsll_android_abi.h"
#ifdef __cplusplus
extern "C" {
#endif
typedef struct hsll_abi_ops {
 hsll_status_t (*clock_read)(void*,hsll_clock_t*);
 hsll_status_t (*permission_state)(void*,uint32_t,uint32_t*);
 hsll_status_t (*session_open)(void*,hsll_session_t*);
 hsll_status_t (*session_close)(void*,hsll_session_t);
 hsll_status_t (*camera_roi_green)(void*,hsll_session_t,const hsll_roi_t*,hsll_optical_t*);
 hsll_status_t (*health_connect_write)(void*,hsll_session_t,const hsll_record_t*);
} hsll_abi_ops_t;
typedef enum hsll_ctrl_state {
 HSLL_CTRL_UNINITIALIZED=0, HSLL_CTRL_READY=1, HSLL_CTRL_SESSION_OPEN=2,
 HSLL_CTRL_STOPPED=3, HSLL_CTRL_FAULTED=4
} hsll_ctrl_state_t;
typedef struct hsll_queue_entry {
 hsll_record_t record;
 uint64_t enqueued_monotonic_ms,enqueued_wall_ms,next_attempt_monotonic_ms;
 uint32_t retries;
} hsll_queue_entry_t;
typedef struct hsll_ctrl {
 uint32_t abi_version;
 hsll_ctrl_state_t state;
 const hsll_abi_ops_t *ops;
 void *abi_ctx;
 hsll_session_t session;
 hsll_queue_entry_t queue[HSLL_QUEUE_CAPACITY];
 uint32_t queue_head,queue_count,writer_active;
 hsll_clock_t last_clock;
} hsll_ctrl_t;
hsll_status_t hsll_ctrl_init(hsll_ctrl_t*,const hsll_abi_ops_t*,void*);
hsll_status_t hsll_ctrl_step(hsll_ctrl_t*,const hsll_roi_t*);
hsll_status_t hsll_ctrl_stop(hsll_ctrl_t*);
uint32_t hsll_ctrl_queue_count(const hsll_ctrl_t*);
#ifdef __cplusplus
}
#endif
#endif
