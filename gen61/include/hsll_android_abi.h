#ifndef HSLL_ANDROID_ABI_H
#define HSLL_ANDROID_ABI_H
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
#define HSLL_ABI_VERSION UINT32_C(0x00010000)
#define HSLL_QUEUE_CAPACITY 8u
#define HSLL_RECORD_TTL_MS UINT64_C(300000)
#define HSLL_RETRY_BASE_MS UINT64_C(1000)
#define HSLL_RETRY_MAX_MS UINT64_C(30000)
#define HSLL_MAX_RETRIES 8u
typedef enum hsll_status {
 HSLL_OK=0, HSLL_E_ARGUMENT=-1, HSLL_E_ABI=-2, HSLL_E_PERMISSION=-3,
 HSLL_E_CLOCK=-4, HSLL_E_SESSION=-5, HSLL_E_SENSOR=-6, HSLL_E_QUEUE_FULL=-7,
 HSLL_E_EXPIRED=-8, HSLL_E_WRITE=-9, HSLL_E_STATE=-10, HSLL_E_RETRY_EXHAUSTED=-11
} hsll_status_t;
typedef uint64_t hsll_session_t;
enum hsll_permission_mask {
 HSLL_PERMISSION_CAMERA=UINT32_C(1)<<0,
 HSLL_PERMISSION_HEALTH_CONNECT_WRITE=UINT32_C(1)<<1
};
typedef struct hsll_clock { uint64_t monotonic_ms; uint64_t wall_ms; } hsll_clock_t;
typedef struct hsll_roi { uint32_t x,y,width,height; } hsll_roi_t;
typedef struct hsll_optical { uint32_t green_milli,quality_milli,flags; } hsll_optical_t;
typedef struct hsll_record {
 uint32_t schema_version,record_type;
 uint64_t observed_monotonic_ms,observed_wall_ms;
 uint32_t green_milli,quality_milli,flags,reserved;
} hsll_record_t;
typedef char hsll_abi_u32_must_be_4[(sizeof(uint32_t)==4u)?1:-1];
typedef char hsll_abi_u64_must_be_8[(sizeof(uint64_t)==8u)?1:-1];
typedef char hsll_abi_record_must_be_40[(sizeof(hsll_record_t)==40u)?1:-1];
#ifdef __cplusplus
}
#endif
#endif
