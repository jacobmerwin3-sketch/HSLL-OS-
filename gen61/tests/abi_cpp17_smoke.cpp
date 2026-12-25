#include "hsll_android_abi.h"
#include <type_traits>
static_assert(sizeof(uint32_t)==4u,"uint32_t ABI width");
static_assert(sizeof(uint64_t)==8u,"uint64_t ABI width");
static_assert(sizeof(hsll_record_t)==40u,"record ABI layout");
static_assert(std::is_standard_layout<hsll_record_t>::value,"record must be standard layout");
int main(){return HSLL_ABI_VERSION==0x00010000u?0:1;}
