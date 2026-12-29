"""Offline regression for brand and same-asset profile rename."""
import datetime as dt
import os,unittest
from unittest.mock import Mock,patch
import publish as p
import branding as b
import render,reels,manual_content
from bank import choose
from PIL import Image,ImageDraw

DAY=dt.date(2026,12,29)

class BrandTests(unittest.TestCase):
    def test_exact_asset_alias_and_other_accounts(self):
        uid=b.EXACT_EXAMS_ID
        api=p.ExamsMeta("mock-token",user_id=uid)
        for name in (b.LEGACY_ACCOUNT,b.RENAMED_ACCOUNT):
            api.call=Mock(return_value={"id":uid,"username":name})
            self.assertEqual(api.verify(),uid)
            self.assertEqual(api.verified_username,name)
            api.call.assert_called_once_with(uid,{"fields":"id,username"})
        for user,resultid,name in ((uid,"999",b.RENAMED_ACCOUNT),("999","999",b.RENAMED_ACCOUNT),("999","999",b.LEGACY_ACCOUNT),(uid,uid,"justmockai.nursing"),(uid,uid,"unknown"),(uid,uid,None)):
            with self.subTest(name=name,user=user):
                api=p.ExamsMeta("mock-token",user_id=user)
                api.call=Mock(return_value={"id":resultid,"username":name})
                with self.assertRaises(RuntimeError):api.verify()
                if user!=uid:api.call.assert_not_called()

    def test_profile_context_resets_and_rejects_new_alias_wrong_id(self):
        self.assertEqual(b.current_handle(),"@"+b.LEGACY_ACCOUNT)
        for name in (b.LEGACY_ACCOUNT,b.RENAMED_ACCOUNT):
            with self.assertRaises(RuntimeError),b.verified_profile("999",name):pass
        with b.verified_profile(b.EXACT_EXAMS_ID,b.RENAMED_ACCOUNT):
            self.assertEqual(b.current_handle(),"@"+b.RENAMED_ACCOUNT)
        self.assertEqual(b.current_handle(),"@"+b.LEGACY_ACCOUNT)

    def test_scheduled_and_manual_render_both_verified_names(self):
        def check_caption(cap,name):
            self.assertIn("@"+name,cap)
            self.assertIn("justmockai.com",cap)
            self.assertNotIn("www.justmockai.com",cap)
            self.assertIn("JustMockAI",cap)
            self.assertNotIn("sarkaripe.pages.dev",cap)
            self.assertNotIn("#SarkariPe",cap)
            other=b.RENAMED_ACCOUNT if name==b.LEGACY_ACCOUNT else b.LEGACY_ACCOUNT
            self.assertNotIn("@"+other,cap)
        # A substring alone also matches the old www address. Prove the guard
        # accepts the apex form and rejects the old form before real render tests.
        fixture=f"@{b.LEGACY_ACCOUNT} JustMockAI https://justmockai.com/"
        check_caption(fixture,b.LEGACY_ACCOUNT)
        with self.assertRaises(AssertionError):
            check_caption(fixture.replace("justmockai.com","www.justmockai.com"),b.LEGACY_ACCOUNT)
        for name in (b.LEGACY_ACCOUNT,b.RENAMED_ACCOUNT):
            printed=[];colors=[];actual_tx=b.t.tx
            def capture(*args,**kwargs):
                printed.append(args[2])
                colors.append((args[2],args[4] if len(args)>4 else kwargs.get("fill")))
                return actual_tx(*args,**kwargs)
            with b.verified_profile(b.EXACT_EXAMS_ID,name),patch("approved_template.tx",new=capture):
                for hour in p.SLOTS:
                    with self.subTest(hour=hour,profile=name):
                        qs=choose(hour,DAY,set())
                        if p.SLOTS[hour]=="carousel":
                            cap=render.caption(qs,hour,DAY)
                            images=render.render(qs)
                            self.assertTrue(all(im.size==(1080,1350) for im in images))
                        else:
                            cap=reels.reel_caption(qs,p.SLOTS[hour])
                            plan=p.renderer_for(hour)(qs)
                            self.assertTrue(all(im.size==(1080,1920) for im in plan.frames))
                        check_caption(cap,name)
                for command in manual_content.COUNTS:
                    with self.subTest(command=command,profile=name):
                        qs=manual_content.select(command,"brand-fixture-"+command,[],[])
                        check_caption(manual_content.manual_caption(qs,command),name)
                        images=manual_content.renderer(command)(qs)
                        self.assertTrue(images)
                for value in ("JustMock","AI","@"+name,b.DOMAIN):self.assertIn(value,printed)
                self.assertFalse(any("www.justmockai.com" in str(word) for word in printed))
                self.assertNotIn("Sarkari",printed);self.assertNotIn("Pe",printed)
                self.assertIn(("JustMock",b.WORDMARK_NAVY),colors)
                self.assertIn(("AI",b.AI_VIOLET),colors)

    def test_brand_header_and_promo_text_fit_actual_fonts(self):
        d=ImageDraw.Draw(Image.new("RGB",(1080,1920)))
        self.assertLess(150+b.wordmark_width(d,43)+11,600)
        self.assertLess(149+b.wordmark_width(d,39)+11,560)
        self.assertLess(247+b.wordmark_width(d,75),1020)
        self.assertLess(b.wordmark_width(d,82),880)
        self.assertLess(b.t.tw(d,b.DOMAIN,45,True),880)

    def test_rename_during_live_check_fails_before_reservation(self):
        uid=b.EXACT_EXAMS_ID
        api=p.ExamsMeta("mock-token",user_id=uid)
        api.call=Mock(side_effect=[{"id":uid,"username":b.LEGACY_ACCOUNT},{"id":uid,"username":b.RENAMED_ACCOUNT}])
        api.verify_quota=Mock()
        state=Mock(data=p.fresh())
        qs=choose(6,DAY,set())
        with patch.object(p,"authorize",return_value=("2026-12-29-0600",6)),patch.object(p,"configured_exams_user_id",return_value=uid),patch.object(p,"current_main"),patch.object(p,"State",return_value=state),patch.object(p,"meta",return_value=api),patch.object(p,"build",return_value=(qs,[],"caption","reviewed_bank")),patch.object(p,"TemporaryMedia") as hosted:
            with self.assertRaises(RuntimeError):p.live()
            state.save.assert_not_called();hosted.assert_not_called()
        self.assertEqual(b.current_handle(),"@"+b.LEGACY_ACCOUNT)

    def test_reel_permalink_alias_same_asset_only(self):
        uid=b.EXACT_EXAMS_ID;api=Mock()
        api.call.return_value={"id":"303","media_type":"VIDEO","permalink":"https://www.instagram.com/reel/abc/","owner":{"id":uid},"username":b.RENAMED_ACCOUNT}
        self.assertEqual(p.verified_reel_permalink(api,uid,"303"),"https://www.instagram.com/reel/abc/")
        api.call.return_value["owner"]={"id":"999"}
        with self.assertRaises(RuntimeError):p.verified_reel_permalink(api,"999","303")
        with self.assertRaises(RuntimeError):p.verified_reel_permalink(api,uid,"303")

if __name__=="__main__": unittest.main()
