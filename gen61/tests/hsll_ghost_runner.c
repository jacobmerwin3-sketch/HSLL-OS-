#include "hsll_mock_abi.h"
#include <stdio.h>
static unsigned assertions=0,failures=0;
#define CHECK(e) do{assertions++;if(!(e)){failures++;printf("FAIL %s:%d %s\n",__FILE__,__LINE__,#e);}}while(0)
static const hsll_roi_t ROI={0u,0u,32u,32u};
/* Fixture setup is deliberately outside the assertion counter. */
static void setup(hsll_ctrl_t*c,hsll_mock_abi_t*m){hsll_mock_init(m);(void)hsll_ctrl_init(c,hsll_mock_ops(),m);}
int main(void){hsll_ctrl_t c;hsll_mock_abi_t m;
 hsll_mock_init(&m);CHECK(hsll_ctrl_init(&c,hsll_mock_ops(),&m)==HSLL_OK); /* GT-001 */
 CHECK(c.state==HSLL_CTRL_READY); /* GT-002 */
 CHECK(hsll_ctrl_queue_count(&c)==0u); /* GT-003 */
 CHECK(hsll_ctrl_step(&c,&ROI)==HSLL_OK); /* GT-004 */
 CHECK(m.opens==1u); /* GT-005 */
 CHECK(m.camera_calls==1u); /* GT-006 */
 CHECK(m.writes==1u); /* GT-007 */
 CHECK(m.last_written.green_milli==420000u); /* GT-008 */
 setup(&c,&m);m.permissions=0u;CHECK(hsll_ctrl_step(&c,&ROI)==HSLL_E_PERMISSION); /* GT-009 */
 setup(&c,&m);m.fail_clock=HSLL_E_CLOCK;CHECK(hsll_ctrl_step(&c,&ROI)==HSLL_E_CLOCK); /* GT-010 */
 setup(&c,&m);m.fail_open=HSLL_E_SESSION;CHECK(hsll_ctrl_step(&c,&ROI)==HSLL_E_SESSION); /* GT-011 */
 setup(&c,&m);m.fail_camera=HSLL_E_SENSOR;CHECK(hsll_ctrl_step(&c,&ROI)==HSLL_E_SENSOR); /* GT-012 */
 setup(&c,&m);m.optical.green_milli=1000001u;CHECK(hsll_ctrl_step(&c,&ROI)==HSLL_E_SENSOR); /* GT-013 */
 setup(&c,&m);m.optical.quality_milli=0u;CHECK(hsll_ctrl_step(&c,&ROI)==HSLL_E_SENSOR); /* GT-014 */
 setup(&c,&m);{hsll_roi_t bad={0u,0u,0u,2u};CHECK(hsll_ctrl_step(&c,&bad)==HSLL_E_ARGUMENT);} /* GT-015 */
 setup(&c,&m);m.fail_write=HSLL_E_WRITE;CHECK(hsll_ctrl_step(&c,&ROI)==HSLL_E_WRITE); /* GT-016 */
 CHECK(hsll_ctrl_queue_count(&c)==1u); /* GT-017 */
 m.fail_write=HSLL_OK;m.now.monotonic_ms+=HSLL_RETRY_BASE_MS;CHECK(hsll_ctrl_step(&c,&ROI)==HSLL_OK); /* GT-018 */
 CHECK(m.writes==1u); /* GT-019 */
 setup(&c,&m);CHECK(hsll_ctrl_stop(&c)==HSLL_OK); /* GT-020 */
 CHECK(c.state==HSLL_CTRL_STOPPED); /* GT-021 */
 CHECK(hsll_ctrl_step(&c,&ROI)==HSLL_E_STATE); /* GT-022 */
 printf("Ghost Tests: %u/22 assertions; failures=%u\n",assertions,failures);
 return failures?1:0;}
