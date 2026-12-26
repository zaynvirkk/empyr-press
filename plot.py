"""When things happen in a story, the same for every modelled look of it: each returns 0 before and 1 after, easing between.
Before the first move every look shows the end first (the hook), so everything reads as done."""
from stage import seg


class Buffett:
    BIZ, INS2 = 8, 3

    def __init__(self, clip):
        self.c, self.t0, self.t1, self.card = clip.wd, clip.t0, clip.t1, clip.card

    def flash(self, t):
        return t < self.t0("m1")

    def on(self, t, a, d=.8):
        return 1. if self.flash(t) else seg(t, a, a + d)

    def mill(self, t):  # bought, and how far it has died
        return self.on(t, self.c("m1", 2)), 0. if self.flash(t) else seg(t, self.c("m1", 6), self.c("m1", 9))

    def cash(self, t):  # the mill's cash taken out and carried to the insurer
        return self.on(t, self.c("m2", 5), 1.6), self.on(t, self.c("m3", 2), 2.4)

    def ins(self, t):
        return self.on(t, self.c("m3", 4))

    def customers(self, t):
        return self.on(t, self.t0("m4") + .5, 2.)

    def float(self, t):  # how full the float is
        return 1. if self.flash(t) else .12 * seg(t, self.c("m4", 3), self.t1("m4")) + .3 * seg(t, self.c("m5", 2), self.t1("m5")) + .58 * seg(t, self.t0("m8"), self.c("m9", 10))

    def invest(self, t):
        return self.on(t, self.c("m5", 3), 1.)

    def sees(self, t):  # bought, and its profits coming back
        return self.on(t, self.c("m6", 1)), self.on(t, self.c("m6", 12), 1.4)

    def biz(self, t, k):
        return self.on(t, self.c("m7", 2) + k * .35)

    def ins2(self, t, j):
        return self.on(t, self.c("m8", j * 2))

    def town(self, t):  # the whole map lit at the end
        return 1. if self.flash(t) else seg(t, self.t0("m10"), self.t0("m10") + 3.)
