import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.components import i2c, binary_sensor, sensor
from esphome.const import CONF_ID

DEPENDENCIES = ["i2c"]
AUTO_LOAD = ["binary_sensor", "sensor", "json"]
MULTI_CONF = False
vipera_ns = cg.esphome_ns.namespace("vipera")
Vipera = vipera_ns.class_("Vipera", cg.Component, i2c.I2CDevice)
CONFIG_SCHEMA = cv.Schema({
    cv.GenerateID(): cv.declare_id(Vipera),
    cv.Required("presence"): binary_sensor.binary_sensor_schema(device_class="occupancy"),
    cv.Required("data_valid"): binary_sensor.binary_sensor_schema(device_class="connectivity"),
    cv.Required("zones"): cv.All(cv.ensure_list(binary_sensor.binary_sensor_schema(device_class="occupancy")), cv.Length(min=16, max=16)),
    cv.Optional("ambient"): sensor.sensor_schema(unit_of_measurement="°C", accuracy_decimals=1, device_class="temperature"),
    cv.Optional("blobs"): sensor.sensor_schema(accuracy_decimals=0),
    cv.Optional("threshold", default=2.5): cv.float_range(min=0.5,max=15),
    cv.Optional("min_blob", default=4): cv.int_range(min=1,max=100),
    cv.Optional("emissivity", default=0.95): cv.float_range(min=0.1,max=1),
    cv.Optional("refresh_code", default=3): cv.int_range(min=2,max=4),
    cv.Optional("on_delay", default="300ms"): cv.positive_time_period_milliseconds,
    cv.Optional("off_delay", default="4s"): cv.positive_time_period_milliseconds,
}).extend(cv.COMPONENT_SCHEMA).extend(i2c.i2c_device_schema(0x33))

async def to_code(config):
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
    await i2c.register_i2c_device(var, config)
    cg.add(var.set_presence(await binary_sensor.new_binary_sensor(config["presence"])))
    cg.add(var.set_valid(await binary_sensor.new_binary_sensor(config["data_valid"])))
    for i, c in enumerate(config["zones"]):
        cg.add(var.set_zone_sensor(i, await binary_sensor.new_binary_sensor(c)))
    for name in ("ambient", "blobs"):
        if name in config:
            cg.add(getattr(var, "set_"+name)(await sensor.new_sensor(config[name])))
    for name, setter in (("threshold","set_threshold"),("min_blob","set_min_blob"),("emissivity","set_emissivity"),("refresh_code","set_refresh")):
        cg.add(getattr(var,setter)(config[name]))
    cg.add(var.set_on_delay(config["on_delay"].total_milliseconds))
    cg.add(var.set_off_delay(config["off_delay"].total_milliseconds))
