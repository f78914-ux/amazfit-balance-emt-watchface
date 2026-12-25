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

const STEP_ARCS = Array.from({ length: 21 }, (_, i) => `arcs_step/${i}.png`)
const BAT_ARCS = Array.from({ length: 21 }, (_, i) => `arcs_bat/${i}.png`)
const BAT_LOW_ARCS = Array.from({ length: 21 }, (_, i) => `arcs_bat_low/${i}.png`)
const SPO2_ARCS = Array.from({ length: 21 }, (_, i) => `arcs_spo2/${i}.png`)

const COLOR_INK = 0x0d1b2a
const COLOR_RED = 0xdc2626
const BATTERY_ICON_MAX_W = 21

function pctToStep20(pct) {
  const clamped = Math.max(0, Math.min(100, pct))
  if (clamped <= 0) return 0
  return Math.max(1, Math.min(20, Math.round(clamped / 5)))
}

WatchFace({
  onInit() {
    this.stepSensor = null
    this.batterySensor = null
    this.spo2Sensor = null

    this.stepArcImg = null
    this.batteryArcImg = null
    this.batteryFill = null
    this.spo2ArcImg = null

    this.lastStepIdx = -1
    this.lastBatKey = ''
    this.lastSpo2Idx = -1

    this.onStepChange = null
    this.onBatteryChange = null
    this.onSpo2Change = null
  },

  updateStepArc() {
    if (!this.stepArcImg || !this.stepSensor) return
    try {
      const current = Number(this.stepSensor.getCurrent()) || 0
      const target = Number(this.stepSensor.getTarget()) || 8000
      const pct = target > 0 ? (current / target) * 100 : 0
      const idx = pctToStep20(pct)
      if (idx !== this.lastStepIdx) {
        this.lastStepIdx = idx
        this.stepArcImg.setProperty(prop.SRC, STEP_ARCS[idx])
      }
    } catch (e) {}
  },

  updateBattery() {
    if (!this.batterySensor) return
    try {
      const pct = Math.max(0, Math.min(100, Number(this.batterySensor.getCurrent()) || 0))
      const idx = pctToStep20(pct)
      const isLow = pct < 25
      const key = `${isLow ? 'L' : 'N'}_${idx}`

      if (this.batteryArcImg && key !== this.lastBatKey) {
        this.lastBatKey = key
        this.batteryArcImg.setProperty(prop.SRC, isLow ? BAT_LOW_ARCS[idx] : BAT_ARCS[idx])
      }

      if (this.batteryFill) {
        const w = pct > 0 ? Math.max(2, Math.round((BATTERY_ICON_MAX_W * pct) / 100)) : 0
        this.batteryFill.setProperty(prop.MORE, {
          x: 345,
          y: 122,
          w,
          h: 9,
          radius: 2,
          color: isLow ? COLOR_RED : COLOR_INK,
        })
      }
    } catch (e) {}
  },

  updateSpo2Arc() {
    if (!this.spo2ArcImg || !this.spo2Sensor) return
    try {
      const res = this.spo2Sensor.getCurrent()
      const val = res && typeof res.value === 'number' ? res.value : 0
      const idx = pctToStep20(val)
      if (idx !== this.lastSpo2Idx) {
        this.lastSpo2Idx = idx
        this.spo2ArcImg.setProperty(prop.SRC, SPO2_ARCS[idx])
      }
    } catch (e) {}
  },

  build() {
    const NORMAL = show_level.ONLY_NORMAL

    // 1. Pre-rendered 480x480 structural dial & AMOLED-optimized 60-tick bezel
    createWidget(widget.IMG, {
      x: 0,
      y: 0,
      w: 480,
      h: 480,
      src: 'bg.png',
      show_level: NORMAL,
    })

    // 2. Dedicated high-palette layers: Maltese Cross + Star of Life crest & crisp ECG waveform
    createWidget(widget.IMG, {
      x: 178,
      y: 62,
      w: 124,
      h: 82,
      src: 'crest.png',
      show_level: NORMAL,
    })

    createWidget(widget.IMG, {
      x: 126,
      y: 344,
      w: 102,
      h: 28,
      src: 'ecg.png',
      show_level: NORMAL,
    })

    // 3. Ultra-smooth pre-rendered 4x-supersampled curved progress arcs (zero hardware jaggedness)
    this.stepArcImg = createWidget(widget.IMG, {
      x: 50,
      y: 74,
      w: 102,
      h: 114,
      src: STEP_ARCS[0],
      show_level: NORMAL,
    })

    this.batteryArcImg = createWidget(widget.IMG, {
      x: 328,
      y: 74,
      w: 102,
      h: 114,
      src: BAT_ARCS[0],
      show_level: NORMAL,
    })

    this.spo2ArcImg = createWidget(widget.IMG, {
      x: 330,
      y: 314,
      w: 82,
      h: 84,
      src: SPO2_ARCS[0],
      show_level: NORMAL,
    })

    // Battery icon dynamic inner fill bar
    this.batteryFill = createWidget(widget.FILL_RECT, {
      x: 345,
      y: 122,
      w: 0,
      h: 9,
      radius: 2,
      color: COLOR_INK,
      show_level: NORMAL,
    })

    // 4. Upper-Left Steps Count (opaque pre-blended digits)
    createWidget(widget.TEXT_IMG, {
      x: 82,
      y: 139,
      w: 88,
      h: 24,
      font_array: WING_DIGITS,
      h_space: 1,
      align_h: align.CENTER_H,
      type: data_type.STEP,
      show_level: NORMAL,
    })

    // 5. Upper-Right Battery Percentage (opaque pre-blended digits)
    createWidget(widget.TEXT_IMG, {
      x: 318,
      y: 139,
      w: 80,
      h: 24,
      font_array: WING_DIGITS,
      h_space: 1,
      align_h: align.CENTER_H,
      type: data_type.BATTERY,
      unit_en: 'data/wing_pct.png',
      unit_sc: 'data/wing_pct.png',
      unit_tc: 'data/wing_pct.png',
      show_level: NORMAL,
    })

    // 6. Hero Condensed Tactical Time: HH:MM + AM/PM + Fire Red :SS (opaque white sprites)
    createWidget(widget.IMG_TIME, {
      hour_zero: 1,
      hour_startX: 82,
      hour_startY: 194,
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
      second_startY: 230,
      second_array: SEC_DIGITS,
      second_space: 1,
      second_align: align.LEFT,
      am_x: 356,
      am_y: 202,
      am_en_path: 'time/am.png',
      am_sc_path: 'time/am.png',
      am_tc_path: 'time/am.png',
      pm_x: 356,
      pm_y: 202,
      pm_en_path: 'time/pm.png',
      pm_sc_path: 'time/pm.png',
      pm_tc_path: 'time/pm.png',
      show_level: NORMAL,
    })

    // 7. Bilingual Date & Weekday Row: "12月24日 週四 | DEC 24 THU"
    createWidget(widget.IMG_DATE, {
      month_startX: 92,
      month_startY: 284,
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
      y: 284,
      week_en: WEEK_ZH,
      week_sc: WEEK_ZH,
      week_tc: WEEK_ZH,
      show_level: NORMAL,
    })

    createWidget(widget.IMG_DATE, {
      month_startX: 250,
      month_startY: 284,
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
      x: 331,
      y: 284,
      week_en: WEEK_EN,
      week_sc: WEEK_EN,
      week_tc: WEEK_EN,
      show_level: NORMAL,
    })

    // 8. Bottom-Left Heart Rate Value (right-aligned next to "BPM")
    createWidget(widget.TEXT_IMG, {
      x: 135,
      y: 315,
      w: 52,
      h: 28,
      font_array: VITAL_DIGITS,
      h_space: 1,
      align_h: align.RIGHT,
      type: data_type.HEART,
      invalid_image: 'data/vital_dash.png',
      show_level: NORMAL,
    })

    // 9. Bottom-Right Blood Oxygen SpO2 Value (right-aligned next to O2 droplet)
    createWidget(widget.TEXT_IMG, {
      x: 248,
      y: 315,
      w: 73,
      h: 28,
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

    // 10. Quick-Launch Tap Zones (Steps, Heart Rate, SpO2)
    createWidget(widget.IMG_CLICK, {
      x: 56,
      y: 90,
      w: 120,
      h: 98,
      src: 'data/empty.png',
      type: data_type.STEP,
      show_level: NORMAL,
    })

    createWidget(widget.IMG_CLICK, {
      x: 84,
      y: 310,
      w: 154,
      h: 84,
      src: 'data/empty.png',
      type: data_type.HEART,
      show_level: NORMAL,
    })

    createWidget(widget.IMG_CLICK, {
      x: 242,
      y: 310,
      w: 154,
      h: 84,
      src: 'data/empty.png',
      type: data_type.SPO2,
      show_level: NORMAL,
    })

    // 11. Live Sensor Listeners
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
