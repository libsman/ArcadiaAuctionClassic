from pathlib import Path
import unittest
from lupa.lua51 import LuaRuntime

ROOT = Path(__file__).resolve().parents[1] / "addon" / "ArcadiaAuctionClassic"
CODE = (ROOT / "Lua/classic.lua").read_text(encoding="utf-8-sig")


class Classic130(unittest.TestCase):
    def setUp(self):
        self.vm = LuaRuntime(unpack_returned_tuples=True)
        self.vm.execute("""
            AAC={UX={language="DE"}, BuyOrders={Money=tostring}}
            TEXT=tostring
            function IsFunctionEnable(id) return id==9109 end
            function GetAuctionLinkedWaiverUsage() return 20,100 end
        """)
        self.vm.execute(CODE)

    def test_languages(self):
        for language in "DE EN FR ES PL TR RU JP KR TW CN".split():
            self.vm.globals().AAC.UX.language = language
            self.vm.execute(CODE)
            texts = dict(self.vm.globals().AAC.Classic.t)
            self.assertEqual(len(texts), 20)
            self.assertTrue(all(texts.values()))
            if language != "EN":
                self.assertNotEqual(texts["soon"], "Ending soon")

    def test_waiver(self):
        self.vm.execute("""
            local c=AAC.Classic
            local row={buyoutPrice=80,moneyMode="account"}
            assert(c.Linked(row)==nil)
            row.linkedSeller=true
            local s,n=c.Linked(row)
            assert(n==80 and s:find(c.t.free))
            local lines={"1","2"}
            c.AddFees(lines,{row,row})
            assert(lines[2]:find(c.t.regular))
            row.moneyMode="copper"
            assert(c.Linked(row,0)==c.t.free)
            row.buyoutPrice=0
            assert(c.Linked(row)==nil)
        """)

    def test_classic_controls(self):
        browse = (ROOT / "Lua/aac_browse.lua").read_text(encoding="utf-8-sig")
        self.vm.execute("""
            Browse={}
            AAC.CanRequest=function() return false end
            AAC_BrowseSearchButton={Enable=function() enabled=true end,Disable=function() enabled=false end}
            GetTime=function() return now end
            now=5
        """)
        self.vm.execute(browse[browse.index("local searchFeedbackUntil"):browse.index("function Browse.Frame_OnEvent")]+ "local started=true; "+browse[browse.index("    if not started then return end"):browse.index("AAC_BrowseSearchButton:Disable()")+len("AAC_BrowseSearchButton:Disable()")])
        self.vm.execute("""
            assert(enabled==false)
            now=6.9; Browse.Frame_OnUpdate(); assert(enabled==false)
            now=7; Browse.Frame_OnUpdate(); assert(enabled==true)
        """)
        self.assertNotIn("AAC_Ranges", (ROOT / "Xml/aac_browse.xml").read_text(encoding="utf-8-sig"))
        self.assertNotIn("AAC_CompactSell", (ROOT / "Xml/aac_sell.xml").read_text(encoding="utf-8-sig"))
        self.assertIn("Sell.MAXITEMS = (Sell.extrasOpen and 2 or 3) + num", (ROOT / "Lua/aac_sell.lua").read_text(encoding="utf-8-sig"))

    def test_recent(self):
        self.vm.execute("""
            for _,id in ipairs({1,2,3,4,2}) do
                AAC.Classic.Remember{itemid=id,name="name",texture="icon",buyoutPrice=id}
            end
            assert(#AAC_Viewed==3 and AAC_Viewed[1].id==2 and AAC_Viewed[2].id==4 and AAC_Viewed[3].id==3)
        """)

    def test_market_column_keeps_promoted_time(self):
        self.vm.execute("""
            AAC.SessionGeneration=5
            AAC.SellerTools={generation=5,rows={{link="abc",count=2,mode="account",price=19,market=10,unit=9.5}}}
            AAC.TradingUI={Text=tostring}
            AAC.UX.Number=tostring
            AAC.Sell={List_Update=function() end}
            SecondsToTime=tostring
            function label() return {SetWidth=function() end,SetText=function(self,t) self.text=t end} end
            AAC_SellHeaderPromotionLeftTime=label()
            rowPromotionLeftTime=label()
            local r={link="abc",count=2,moneyMode="account",buyoutPrice=19,promoteTime=5}
            local c=AAC.Classic
            c.MarketPrice("row",r)
            assert(rowPromotionLeftTime.text:find("10") and rowPromotionLeftTime.text:find("300"))
            r.count=1
            c.MarketPrice("row",r)
            assert(not rowPromotionLeftTime.text:find("10"))
            assert(c.ToggleMarket())
            c.MarketPrice("row",r)
            assert(AAC_SellHeaderPromotionLeftTime.text:find("promotionTime"))
        """)
