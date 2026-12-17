##########################################################################
# System/Library/Frameworks/EventKit.framework
##########################################################################
from enum import IntEnum

from rubicon.objc import ObjCClass
from rubicon.objc.runtime import load_library

######################################################################
EventKit = load_library("EventKit")
######################################################################

######################################################################
# EKEvent.h
EKEvent = ObjCClass("EKEvent")

######################################################################
# EKEventStore.h
EKEventStore = ObjCClass("EKEventStore")

##########################################################################
# System/Library/Frameworks/EventKitUI.framework
##########################################################################

######################################################################
EventKitUI = load_library("EventKitUI")
######################################################################

######################################################################
# EKEventEditViewController.h
EKEventEditViewController = ObjCClass("EKEventEditViewController")


class EKEventEditViewAction(IntEnum):
    Canceled = 0
    Saved = 1
    Deleted = 2
