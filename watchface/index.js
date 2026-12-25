import { createWidget, widget, align, prop, show_level, data_type } from '@zos/ui'
import { Step, Battery, BloodOxygen } from '@zos/sensor'

const NUM_0_9 = (prefix) => Array.from({ length: 10 }, (_, i) => `${prefix}${i}.png`)

const TIME_DIGITS = NUM_0_9('time/')
const SEC_DIGITS = NUM_0_9('time/s')
const DATE_DIGITS = NUM_0_9('date/')
const EN_MONTHS = Array.from({ length: 12 }, (_, i) => `date/en_m${i + 1}.png`)
const WEEK_ZH = Array.from({ length: 7 }, (_, i) => `week_zh/${i}.png`)
const WEEK_EN = Array.from({ length: 7 }, (_, i) => `week_en/${i}.png`)
const WING_DIGITS = NUM_0_9('data/wing_')
const VITAL_DIGITS = NUM_0_9('data/vital_')

const COLOR_RED_ARC = 0xdb363a
const COLOR_TEAL = 0x2da1c6
const COLOR_AMBER = 0xd97706
const COLOR_LOW_RED = 0xd63031
const COLOR_NAVY = 0x15253d
const COLOR_SPO2_NAVY = 0x234c76

const BATTERY_ICON_MAX_W = 20

WatchFace({
  onInit() {
    this.stepSensor = null
    this.batterySensor = null
    this.spo2Sensor = null

    this.stepArc = null
    this.batteryArc = null
    this.batteryFill = null
    this.spo2Arc = null

    this.onStepChange = null
    this.onBatteryChange = null
    this.onSpo2Change = null
  },

  updateStepArc() {
    if (!this.stepArc || !this.stepSensor) return
    try {
      const current = Number(this.stepSensor.getCurrent()) || 0
      const target = Number(this.stepSensor.getTarget()) || 8000
      const level = target > 0 ? Math.max(0, Math.min(100, Math.round((current / target) * 100))) : 0
      this.stepArc.setProperty(prop.MORE, {
        center_x: 240,
        center_y: 240,
        radius: 187,
        start_angle: 198,
        end_angle: 238,
        line_width: 8,
        color: COLOR_RED_ARC,
        level,
      })
    } catch (e) {}
  },

  updateBattery() {
    if (!this.batterySensor) return
    try {
      const pct = Math.max(0, Math.min(100, Number(this.batterySensor.getCurrent()) || 0))
      let arcColor = COLOR_TEAL
      let iconColor = COLOR_NAVY
      if (pct < 20) {
        arcColor = COLOR_LOW_RED
        iconColor = COLOR_LOW_RED
      } else if (pct < 35) {
        arcColor = COLOR_AMBER
      }

      if (this.batteryArc) {
        this.batteryArc.setProperty(prop.MORE, {
          center_x: 240,
          center_y: 240,
          radius: 187,
          start_angle: 302,
          end_angle: 342,
          line_width: 8,
          color: arcColor,
          level: pct,
        })
      }

      if (this.batteryFill) {
        const w = pct > 0 ? Math.max(2, Math.round((BATTERY_ICON_MAX_W * pct) / 100)) : 0
        this.batteryFill.setProperty(prop.MORE, {
          x: 347,
          y: 128,
          w,
          h: 8,
          radius: 2,
          color: iconColor,
        })
      }
    } catch (e) {}
  },

  updateSpo2Arc() {
    if (!this.spo2Arc || !this.spo2Sensor) return
    try {
      const res = this.spo2Sensor.getCurrent()
      const val = res && typeof res.value === 'number' ? res.value : 0
      const level = val > 0 ? Math.max(0, Math.min(100, Math.round(val))) : 0
      this.spo2Arc.setProperty(prop.MORE, {
        center_x: 240,
        center_y: 240,
        radius: 180,
        start_angle: 28,
        end_angle: 52,
        line_width: 7,
        color: COLOR_SPO2_NAVY,
        level,
      })
    } catch (e) {}
  },

  build() {
    const NORMAL = show_level.ONLY_NORMAL

    // 1. Pre-rendered 480x480 Fire & EMT Special Edition background
    createWidget(widget.IMG, {
      x: 0,
      y: 0,
      w: 480,
      h: 480,
      src: 'bg.png',
      show_level: NORMAL,
    })

    // 2. Curved Progress Arcs (Steps Left-Red, Battery Right-Teal, SpO2 Bottom-Right Navy)
    this.stepArc = createWidget(widget.ARC_PROGRESS, {
      center_x: 240,
      center_y: 240,
      radius: 187,
      start_angle: 198,
      end_angle: 238,
      line_width: 8,
      color: COLOR_RED_ARC,
      level: 0,
      show_level: NORMAL,
    })

    this.batteryArc = createWidget(widget.ARC_PROGRESS, {
      center_x: 240,
      center_y: 240,
      radius: 187,
      start_angle: 302,
      end_angle: 342,
      line_width: 8,
      color: COLOR_TEAL,
      level: 0,
      show_level: NORMAL,
    })

    this.spo2Arc = createWidget(widget.ARC_PROGRESS, {
      center_x: 240,
      center_y: 240,
      radius: 180,
      start_angle: 28,
      end_angle: 52,
      line_width: 7,
      color: COLOR_SPO2_NAVY,
      level: 0,
      show_level: NORMAL,
    })

    // Battery icon dynamic inner fill bar
    this.batteryFill = createWidget(widget.FILL_RECT, {
      x: 347,
      y: 128,
      w: 0,
      h: 8,
      radius: 2,
      color: COLOR_NAVY,
      show_level: NORMAL,
    })

    // 3. Upper-Left Steps Count
    createWidget(widget.TEXT_IMG, {
      x: 82,
      y: 142,
      w: 88,
      h: 22,
      font_array: WING_DIGITS,
      h_space: 1,
      align_h: align.CENTER_H,
      type: data_type.STEP,
      show_level: NORMAL,
    })

    // 4. Upper-Right Battery Percentage
    createWidget(widget.TEXT_IMG, {
      x: 318,
      y: 142,
      w: 80,
      h: 22,
      font_array: WING_DIGITS,
      h_space: 1,
      align_h: align.CENTER_H,
      type: data_type.BATTERY,
      unit_en: 'data/wing_pct.png',
      unit_sc: 'data/wing_pct.png',
      unit_tc: 'data/wing_pct.png',
      show_level: NORMAL,
    })

    // 5. Center Digital Time: HH:MM (navy) + AM/PM + Red Seconds (:SS)
    createWidget(widget.IMG_TIME, {
      hour_zero: 1,
      hour_startX: 76,
      hour_startY: 196,
      hour_array: TIME_DIGITS,
      hour_space: 2,
      hour_align: align.LEFT,
      hour_unit_en: 'time/colon.png',
      hour_unit_sc: 'time/colon.png',
      hour_unit_tc: 'time/colon.png',
      minute_zero: 1,
      minute_follow: 1,
      minute_array: TIME_DIGITS,
      minute_space: 2,
      second_zero: 1,
      second_follow: 0,
      second_startX: 351,
      second_startY: 232,
      second_array: SEC_DIGITS,
      second_space: 1,
      second_align: align.LEFT,
      am_x: 358,
      am_y: 204,
      am_en_path: 'time/am.png',
      am_sc_path: 'time/am.png',
      am_tc_path: 'time/am.png',
      pm_x: 358,
      pm_y: 204,
      pm_en_path: 'time/pm.png',
      pm_sc_path: 'time/pm.png',
      pm_tc_path: 'time/pm.png',
      show_level: NORMAL,
    })

    // 6. Bilingual Date & Weekday Row: Left = "12月24日 週四" | Right = "DEC 24 THU"
    createWidget(widget.IMG_DATE, {
      month_startX: 96,
      month_startY: 283,
      month_zero: 1,
      month_space: 1,
      month_align: align.LEFT,
      month_en_array: DATE_DIGITS,
      month_sc_array: DATE_DIGITS,
      month_tc_array: DATE_DIGITS,
      month_unit_en: 'date/month.png',
      month_unit_sc: 'date/month.png',
      month_unit_tc: 'date/month.png',
      day_follow: 1,
      day_zero: 1,
      day_space: 1,
      day_en_array: DATE_DIGITS,
      day_sc_array: DATE_DIGITS,
      day_tc_array: DATE_DIGITS,
      day_unit_en: 'date/day.png',
      day_unit_sc: 'date/day.png',
      day_unit_tc: 'date/day.png',
      show_level: NORMAL,
    })

    createWidget(widget.IMG_WEEK, {
      x: 194,
      y: 283,
      week_en: WEEK_ZH,
      week_sc: WEEK_ZH,
      week_tc: WEEK_ZH,
      show_level: NORMAL,
    })

    createWidget(widget.IMG_DATE, {
      month_startX: 250,
      month_startY: 283,
      month_is_character: true,
      month_space: 1,
      month_align: align.LEFT,
      month_en_array: EN_MONTHS,
      month_sc_array: EN_MONTHS,
      month_tc_array: EN_MONTHS,
      day_follow: 1,
      day_zero: 1,
      day_space: 1,
      day_en_array: DATE_DIGITS,
      day_sc_array: DATE_DIGITS,
      day_tc_array: DATE_DIGITS,
      show_level: NORMAL,
    })

    createWidget(widget.IMG_WEEK, {
      x: 329,
      y: 283,
      week_en: WEEK_EN,
      week_sc: WEEK_EN,
      week_tc: WEEK_EN,
      show_level: NORMAL,
    })

    // 7. Bottom-Left Heart Rate Value (right-aligned next to "BPM")
    createWidget(widget.TEXT_IMG, {
      x: 136,
      y: 319,
      w: 48,
      h: 26,
      font_array: VITAL_DIGITS,
      h_space: 1,
      align_h: align.RIGHT,
      type: data_type.HEART,
      invalid_image: 'data/vital_dash.png',
      show_level: NORMAL,
    })

    // 8. Bottom-Right Blood Oxygen SpO2 Value (right-aligned next to O2 droplet)
    createWidget(widget.TEXT_IMG, {
      x: 252,
      y: 319,
      w: 72,
      h: 26,
      font_array: VITAL_DIGITS,
      h_space: 1,
      align_h: align.RIGHT,
      type: data_type.SPO2,
      unit_en: 'data/vital_pct.png',
      unit_sc: 'data/vital_pct.png',
      unit_tc: 'data/vital_pct.png',
      invalid_image: 'data/vital_dash.png',
      show_level: NORMAL,
    })

    // 9. Quick-Launch Tap Shortcuts (Steps, Heart Rate, SpO2)
    createWidget(widget.IMG_CLICK, {
      x: 56,
      y: 92,
      w: 120,
      h: 94,
      src: 'data/empty.png',
      type: data_type.STEP,
      show_level: NORMAL,
    })

    createWidget(widget.IMG_CLICK, {
      x: 84,
      y: 310,
      w: 154,
      h: 82,
      src: 'data/empty.png',
      type: data_type.HEART,
      show_level: NORMAL,
    })

    createWidget(widget.IMG_CLICK, {
      x: 242,
      y: 310,
      w: 154,
      h: 82,
      src: 'data/empty.png',
      type: data_type.SPO2,
      show_level: NORMAL,
    })

    // 10. Live Sensor Listeners for Curved Progress Arcs
    try {
      this.stepSensor = new Step()
      this.onStepChange = () => this.updateStepArc()
      this.stepSensor.onChange(this.onStepChange)
      this.updateStepArc()
    } catch (e) {}

    try {
      this.batterySensor = new Battery()
      this.onBatteryChange = () => this.updateBattery()
      this.batterySensor.onChange(this.onBatteryChange)
      this.updateBattery()
    } catch (e) {}

    try {
      this.spo2Sensor = new BloodOxygen()
      this.onSpo2Change = () => this.updateSpo2Arc()
      this.spo2Sensor.onChange(this.onSpo2Change)
      this.updateSpo2Arc()
    } catch (e) {}

    createWidget(widget.WIDGET_DELEGATE, {
      resume_call: () => {
        this.updateStepArc()
        this.updateBattery()
        this.updateSpo2Arc()
      },
    })
  },

  onDestroy() {
    try {
      if (this.stepSensor && this.onStepChange) {
        this.stepSensor.offChange(this.onStepChange)
      }
    } catch (e) {}
    try {
      if (this.batterySensor && this.onBatteryChange) {
        this.batterySensor.offChange(this.onBatteryChange)
      }
    } catch (e) {}
    try {
      if (this.spo2Sensor && this.onSpo2Change) {
        this.spo2Sensor.offChange(this.onSpo2Change)
      }
    } catch (e) {}
  },
})
