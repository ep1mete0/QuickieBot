from tools_functions.tool_search import tool_search
from tools_functions.tool_images import tool_display_image
from tools_functions.tool_celebrity import tool_celebrity
from tools_functions.tool_cart import tool_add_cart, tool_display_cart, tool_clear_cart
from tools_functions.tool_locations import tool_display_locations, tool_add_location, tool_change_location
from tools_functions.tool_quote import tool_quote
from tools_functions.tool_orders import tool_display_orders, tool_confirm_order

tools = [
    tool_search,
    tool_add_cart,
    tool_display_image,
    tool_celebrity,
    tool_display_cart,
    tool_clear_cart,
    tool_display_locations,
    tool_add_location,
    tool_change_location,
    tool_quote,
    tool_display_orders,
    tool_confirm_order
]
