from cudatext import (
    ed_handles,
    timer_proc,
    TIMER_START_ONE,
    PROP_MODIFIED,
)
import cudatext_cmd as cmds


class Command:
    def __init__(self):
        self._ready = False
        self._app_exiting = False
        self._waiting_replacement = False

    def _reset_exit_state(self, tag=''):
        self._app_exiting = False

    def on_start2(self, ed_self):
        # Ignore internal tab operations during application/session startup.
        self._ready = True

    def on_exit_pre(self, ed_self):
        self._app_exiting = True
        self._waiting_replacement = False

    def on_close_pre(self, ed_self):
        if not self._ready or self._app_exiting:
            return

        if len(ed_handles()) != 1:
            self._waiting_replacement = False
            return

        modified = bool(ed_self.get_prop(PROP_MODIFIED))
        is_blank_untitled = (
            ed_self.get_filename() == '' and
            ed_self.get_text_all() == '' and
            not modified
        )

        # CudaText refuses to close its single normal blank tab.
        # It is not a real document, so exit directly.
        if is_blank_untitled:
            self._waiting_replacement = False
            self._app_exiting = True
            ed_self.cmd(cmds.cmd_FileExit)

            # If File Exit is cancelled or fails, re-enable the plugin.
            timer_proc(TIMER_START_ONE, self._reset_exit_state, 1000)
            return False

        # Let CudaText close the real document normally.
        # For modified documents this includes native Save / Don't Save / Cancel.
        # If closing succeeds, CudaText will create a replacement blank tab.
        self._waiting_replacement = True

    def on_tab_add(self, ed_self):
        if not self._ready or self._app_exiting:
            return

        if not self._waiting_replacement:
            return

        handles = list(ed_handles())

        # If another tab was added after a cancelled close, this is not the
        # automatic replacement of the last closed document.
        if len(handles) != 1:
            self._waiting_replacement = False
            return

        is_blank_untitled = (
            ed_self.get_filename() == '' and
            ed_self.get_text_all() == '' and
            not bool(ed_self.get_prop(PROP_MODIFIED))
        )

        if not is_blank_untitled:
            return

        # The old document is already gone and this is the new live blank tab.
        # Exit immediately from this editor; no polling or artificial delay.
        self._waiting_replacement = False
        self._app_exiting = True
        ed_self.cmd(cmds.cmd_FileExit)

        # If File Exit is cancelled or fails, re-enable the plugin.
        timer_proc(TIMER_START_ONE, self._reset_exit_state, 1000)
