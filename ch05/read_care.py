"""Lists the shop's resources and templates, then reads two care notes by URI.
Book: Chapter 5, section 5.2
Run: python -m ch05.read_care
"""
import asyncio
import sys

from mcp import Client, StdioServerParameters

SERVER = StdioServerParameters(command=sys.executable,
                               args=["-m", "brackenfold.server"])


# region: read-care
async def main() -> None:
    async with Client(SERVER) as client:
        listed = await client.list_resources()  # ① what is there
        print("resources:", len(listed.resources))
        for resource in listed.resources[:3]:
            print(" ", resource.uri, "|", resource.name, "|",
                  resource.mime_type)
        templates = await client.list_resource_templates()  # ② shapes
        for template in templates.resource_templates:
            print("template:", template.uri_template, "|", template.name)
        for sku in ("LAV-HID", "DEL-ELA"):
            uri = f"brackenfold://plants/{sku}/care"  # ③ built by us
            read = await client.read_resource(uri)
            for content in read.contents:  # ④ one or more parts
                print("---", content.uri, content.mime_type)
                print(content.text.strip())


if __name__ == "__main__":
    asyncio.run(main())
# endregion
