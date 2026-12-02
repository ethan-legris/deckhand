// Deckhand Focus: exposes focus changes over the session bus (dev.deckhand.Focus).
//
// STATUS: skeleton written against the GNOME 46 extension API and NOT yet validated on a
// running shell (roadmap step 4). Expect small adjustments, notably around how multi-value
// D-Bus replies are returned.

import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import Shell from 'gi://Shell';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';

const BUS_NAME = 'dev.deckhand.Focus';
const OBJECT_PATH = '/dev/deckhand/Focus';

const INTERFACE_XML = `
<node>
  <interface name="dev.deckhand.Focus">
    <method name="GetFocused">
      <arg type="s" direction="out" name="app_id"/>
      <arg type="s" direction="out" name="title"/>
    </method>
    <method name="ListApps">
      <arg type="as" direction="out" name="app_ids"/>
    </method>
    <method name="Activate">
      <arg type="s" direction="in" name="app_id"/>
      <arg type="b" direction="out" name="activated"/>
    </method>
    <signal name="FocusChanged">
      <arg type="s" name="app_id"/>
      <arg type="s" name="title"/>
    </signal>
  </interface>
</node>`;

export default class DeckhandFocus extends Extension {
    enable() {
        this._tracker = Shell.WindowTracker.get_default();
        this._apps = Shell.AppSystem.get_default();

        this._dbus = Gio.DBusExportedObject.wrapJSObject(INTERFACE_XML, this);
        this._dbus.export(Gio.DBus.session, OBJECT_PATH);
        this._ownerId = Gio.bus_own_name_on_connection(
            Gio.DBus.session, BUS_NAME, Gio.BusNameOwnerFlags.NONE, null, null);

        this._focusId = global.display.connect('notify::focus-window', () => {
            const [appId, title] = this._focused();
            this._dbus.emit_signal('FocusChanged', new GLib.Variant('(ss)', [appId, title]));
        });
    }

    disable() {
        if (this._focusId) {
            global.display.disconnect(this._focusId);
            this._focusId = null;
        }
        if (this._ownerId) {
            Gio.bus_unown_name(this._ownerId);
            this._ownerId = null;
        }
        this._dbus?.unexport();
        this._dbus = null;
        this._tracker = null;
        this._apps = null;
    }

    _focused() {
        const window = global.display.focus_window;
        if (!window)
            return ['', ''];
        const app = this._tracker.get_window_app(window);
        return [app?.get_id() ?? '', window.get_title() ?? ''];
    }

    // D-Bus methods -----------------------------------------------------------------

    GetFocused() {
        return this._focused();
    }

    ListApps() {
        return this._apps.get_running().map(app => app.get_id());
    }

    Activate(appId) {
        const app = this._apps.get_running().find(a => a.get_id() === appId);
        if (!app)
            return false;
        app.activate();
        return true;
    }
}
