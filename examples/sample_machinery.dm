// Sample DM file used by the parser tests. Tabs only!
#define MAX_CHARGE 1000
#define STATE_OFF 0
#define STATE_ON 1
#define MULTI(x, y) ((x) + \
	(y))
#include "other.dm"

/obj/machinery/apc
	name = "APC"
	density = TRUE
	var/charge = MAX_CHARGE
	var/list/obj/item/held_items = list()
	var/static/count = 0

	proc/process_tick(delta)
		if(charge > 0)
			charge -= 1  // comment with "quote
			return TRUE
		return FALSE

	verb/toggle_power()
		set name = "Toggle Power"
		set category = "Object"
		set src in view(1)
		charge = !charge

/obj/machinery/apc/high_capacity
	charge = 2000

/obj/machinery/apc/high_capacity/proc/Initialize(mapload)
	. = ..()
	var/msg = "text [charge ? "yes" : "no"] end"
	msg += {"multi
line"}
	return TRUE

/proc/global_helper(var/x as num)
	return x * 2

#ifdef TESTING
/obj/debug_thing
	name = "debug"
#else
/obj/release_thing
	name = "release"
#endif

SUBSYSTEM_DEF(air)
	name = "Air"
	flags = SS_BACKGROUND

	proc/fire(resumed = FALSE)
		return
