#include "hsll_mock_abi.h"
#include <stdio.h>
static unsigned assertions=0,failures=0;
#define CHECK(e) do{assertions++;if(!(e)){failures++;printf("FAIL %s:%d %s\n",__FILE__,__LINE__,#e);}}while(0)
static const hsll_roi_t ROI={0u,0u,32u,32u};
static void setup(hsll_ctrl_t*c,hsll_mock_abi_t*m){hsll_mock_init(m);(void)hsll_ctrl_init(c,hsll_mock_ops(),m);}
int main(void){hsll_ctrl_t c;hsll_mock_abi_t m;
 hsll_mock_init(&m);CHECK(hsll_ctrl_init(&c,hsll_mock_ops(),&m)==HSLL_OK); /* GT-001 */
 CHECK(c.state==HSLL_CTRL_READY); /* GT-002 */
 CHECK(hsll_ctrl_step(&c,&ROI)==HSLL_OK); /* GT-003 */
 CHECK(m.opens==1u); /* GT-004 */
 CHECK(m.camera_calls==1u); /* GT-005 */
 CHECK(m.writes==1u); /* GT-006 */
 CHECK(m.last_written.green_milli==420000u); /* GT-007 */
 setup(&c,&m);m.permissions=0u;CHECK(hsll_ctrl_step(&c,&ROI)==HSLL_E_PERMISSION); /* GT-008 */
 setup(&c,&m);m.fail_permission=HSLL_E_PERMISSION;CHECK(hsll_ctrl_step(&c,&ROI)==HSLL_E_PERMISSION); /* GT-009 */
 setup(&c,&m);m.fail_clock=HSLL_E_CLOCK;CHECK(hsll_ctrl_step(&c,&ROI)==HSLL_E_CLOCK); /* GT-010 */
 setup(&c,&m);(void)hsll_ctrl_step(&c,&ROI);m.now.monotonic_ms--;CHECK(hsll_ctrl_step(&c,&ROI)==HSLL_E_CLOCK); /* GT-011 */
 setup(&c,&m);m.fail_open=HSLL_E_SESSION;m.partial_open=1u;CHECK(hsll_ctrl_step(&c,&ROI)==HSLL_E_SESSION&&m.closes==1u); /* GT-012 */
 setup(&c,&m);m.fail_camera=HSLL_E_SENSOR;CHECK(hsll_ctrl_step(&c,&ROI)==HSLL_E_SENSOR); /* GT-013 */
 setup(&c,&m);m.optical.green_milli=1000001u;CHECK(hsll_ctrl_step(&c,&ROI)==HSLL_E_SENSOR); /* GT-014 */
 setup(&c,&m);{hsll_roi_t bad={0u,0u,0u,2u};CHECK(hsll_ctrl_step(&c,&bad)==HSLL_E_ARGUMENT);} /* GT-015 */
 setup(&c,&m);m.fail_write=HSLL_E_WRITE;CHECK(hsll_ctrl_step(&c,&ROI)==HSLL_E_WRITE); /* GT-016 */
 CHECK(hsll_ctrl_queue_count(&c)==1u); /* GT-017 */
 m.fail_write=HSLL_OK;m.now.monotonic_ms+=HSLL_RETRY_BASE_MS;CHECK(hsll_ctrl_step(&c,&ROI)==HSLL_OK&&m.writes==1u); /* GT-018 */
 setup(&c,&m);m.fail_write=HSLL_E_WRITE;{unsigned i;(void)hsll_ctrl_step(&c,&ROI);for(i=1u;i<HSLL_QUEUE_CAPACITY;i++)(void)hsll_ctrl_step(&c,&ROI);CHECK(hsll_ctrl_queue_count(&c)==HSLL_QUEUE_CAPACITY&&hsll_ctrl_step(&c,&ROI)==HSLL_E_QUEUE_FULL);} /* GT-019 */
 setup(&c,&m);m.fail_write=HSLL_E_WRITE;(void)hsll_ctrl_step(&c,&ROI);m.fail_write=HSLL_OK;m.now.monotonic_ms+=HSLL_RECORD_TTL_MS;CHECK(hsll_ctrl_step(&c,&ROI)==HSLL_E_EXPIRED); /* GT-020 */
 setup(&c,&m);m.fail_write=HSLL_E_WRITE;(void)hsll_ctrl_step(&c,&ROI);m.fail_write=HSLL_OK;m.now.monotonic_ms++;m.now.wall_ms+=HSLL_RECORD_TTL_MS;CHECK(hsll_ctrl_step(&c,&ROI)==HSLL_E_EXPIRED); /* GT-021 */
 setup(&c,&m);(void)hsll_ctrl_step(&c,&ROI);CHECK(hsll_ctrl_stop(&c)==HSLL_OK&&m.closes==1u&&c.state==HSLL_CTRL_STOPPED); /* GT-022 */
 setup(&c,&m);(void)hsll_ctrl_step(&c,&ROI);m.permissions=0u;CHECK(hsll_ctrl_step(&c,&ROI)==HSLL_E_PERMISSION&&m.closes==1u&&c.state==HSLL_CTRL_READY&&c.session==0u); /* GT-023 */
 setup(&c,&m);(void)hsll_ctrl_step(&c,&ROI);m.permissions=0u;m.fail_close=HSLL_E_SESSION;CHECK(hsll_ctrl_step(&c,&ROI)==HSLL_E_SESSION&&c.state==HSLL_CTRL_FAULTED&&c.session==0u); /* GT-024 */
 setup(&c,&m);m.fail_open=HSLL_E_SESSION;m.partial_open=1u;m.fail_close=HSLL_E_SESSION;CHECK(hsll_ctrl_step(&c,&ROI)==HSLL_E_SESSION&&c.state==HSLL_CTRL_FAULTED&&c.session!=0u); /* GT-025 */
 printf("Ghost Tests: %u/25 assertions; failures=%u\n",assertions,failures);
 return failures?1:0;}
