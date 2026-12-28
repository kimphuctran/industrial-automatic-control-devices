#ifndef PACKAGE_INSPECTION_HPP
#define PACKAGE_INSPECTION_HPP

#include <stdint.h>

namespace inspection {
enum State { Disabled = 0, WaitClear = 1, Armed = 2 };
enum Event { NoEvent = 0, Accept = 1, Review = 2 };

struct Result {
    State state;
    Event event;
};

class Inspector {
public:
    Result scan(bool run, bool present, bool quality_ok, int32_t mass_g) {
        Event event = NoEvent;
        if (!run) {
            state_ = Disabled;
        } else if (state_ == Disabled) {
            state_ = WaitClear;
        } else if (!present) {
            state_ = Armed;
        } else if (state_ == Armed) {
            state_ = WaitClear;
            event = quality_ok && mass_g >= 990 && mass_g <= 1010 ? Accept : Review;
        }
        return {state_, event};
    }

private:
    State state_ = Disabled;
};
}  // namespace inspection
#endif
