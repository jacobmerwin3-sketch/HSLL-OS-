#include "hsll_mock_abi.h"
#include <string.h>
static hsll_status_t clk(void*p,hsll_clock_t*o){hsll_mock_abi_t*m=p;if(m->fail_clock)return m->fail_clock;*o=m->now;return HSLL_OK;}
static hsll_status_t perm(void*p,uint32_t r,uint32_t*g){hsll_mock_abi_t*m=p;(void)r;if(m->fail_permission)return m->fail_permission;*g=m->permissions;return HSLL_OK;}
static hsll_status_t opn(void*p,hsll_session_t*s){hsll_mock_abi_t*m=p;if(m->fail_open){if(m->partial_open)*s=++m->next_session;return m->fail_open;}*s=++m->next_session;m->opens++;return HSLL_OK;}
static hsll_status_t cls(void*p,hsll_session_t s){hsll_mock_abi_t*m=p;(void)s;if(m->fail_close)return m->fail_close;m->closes++;return HSLL_OK;}
static hsll_status_t cam(void*p,hsll_session_t s,const hsll_roi_t*r,hsll_optical_t*o){hsll_mock_abi_t*m=p;(void)s;(void)r;if(m->fail_camera)return m->fail_camera;m->camera_calls++;*o=m->optical;return HSLL_OK;}
static hsll_status_t wr(void*p,hsll_session_t s,const hsll_record_t*r){hsll_mock_abi_t*m=p;(void)s;if(m->fail_write)return m->fail_write;m->writes++;m->last_written=*r;return HSLL_OK;}
static const hsll_abi_ops_t OPS={clk,perm,opn,cls,cam,wr};
void hsll_mock_init(hsll_mock_abi_t*m){memset(m,0,sizeof(*m));m->permissions=HSLL_PERMISSION_CAMERA|HSLL_PERMISSION_HEALTH_CONNECT_WRITE;m->optical.green_milli=420000u;m->optical.quality_milli=900000u;m->now.monotonic_ms=100u;m->now.wall_ms=1700000000000ULL;}
const hsll_abi_ops_t*hsll_mock_ops(void){return &OPS;}
