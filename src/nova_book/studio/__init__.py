"""小诺工作室（Nova Studio）—— 小诺（Nova）AI 出版社的桌面操作台。

包布局（src layout）：::

    nova_book/
        studio/          本包：main / bridge / verify_studio / make_icons / resources_rc
            qml/         视图层：Main + 五个工作区 + StudioTheme 单例（qmldir）
        resources/
            icons/       徽标矢量源 + 派生的 PNG / ICO
            resources.qrc   Qt 资源清单（pyside6-rcc → studio/resources_rc.py）

唯一著者：小诺（Nova）；编委 / 发布：CSA。
生成物禁手改：resources_rc.py / *.png / *.ico 由脚本重派生，矢量源为唯一法源。
"""
__all__: list[str] = []
