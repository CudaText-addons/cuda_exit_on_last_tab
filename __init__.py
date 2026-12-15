import cudatext as app
import cudatext_cmd as cmds

def ed_empty(ed_self):
    return (
            ed_self.get_prop(app.PROP_FN, '*') == '' and
            ed_self.get_line_count() == 1 and
            ed_self.get_line_len(0) == 0 and
            not ed_self.get_prop(app.PROP_MODIFIED)
        )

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

        if len(app.ed_handles()) != 1:
            self._waiting_replacement = False
            return

        # CudaText refuses to close its single normal blank tab.
        # It is not a real document, so exit directly.
        if ed_empty(ed_self):
            self._waiting_replacement = False
            self._app_exiting = True
            ed_self.cmd(cmds.cmd_FileExit)

            # If File Exit is cancelled or fails, re-enable the plugin.
            app.timer_proc(app.TIMER_START_ONE, self._reset_exit_state, 1000)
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

        handles = list(app.ed_handles())

        # If another tab was added after a cancelled close, this is not the
        # automatic replacement of the last closed document.
        if len(handles) != 1:
            self._waiting_replacement = False
            return

        if not ed_empty(ed_self):
            return

        # The old document is already gone and this is the new live blank tab.
        # Exit immediately from this editor; no polling or artificial delay.
        self._waiting_replacement = False
        self._app_exiting = True
        ed_self.cmd(cmds.cmd_FileExit)

        # If File Exit is cancelled or fails, re-enable the plugin.
        app.timer_proc(app.TIMER_START_ONE, self._reset_exit_state, 1000)
