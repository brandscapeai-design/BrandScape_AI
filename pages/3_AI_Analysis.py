import streamlit as st

from database.db import (
    init_database,
    get_all_projects,
    get_project_by_id
)

from database.prompt_db import (
    init_prompt_database,
    save_project_prompt
)

from services.prompt_service import (
    build_background_prompt
)

from services.providers.gemini_prompt_provider import (
    generate_professional_prompt
)


st.set_page_config(
    page_title="AI Analysis | BrandScape AI",
    page_icon="🧠",
    layout="wide"
)


# التأكد من وجود جداول قاعدة البيانات
init_database()
init_prompt_database()


st.title("🧠 تحليل المشروع بالذكاء الاصطناعي")

st.write(
    """
    اختر مشروعًا محفوظًا ليقوم Gemini بتحليل البراند
    وتحويل معلوماته إلى Prompt بصري احترافي.
    """
)

st.divider()


# قراءة جميع المشاريع
projects = get_all_projects()


if not projects:
    st.info(
        "لا توجد مشاريع محفوظة. "
        "أنشئ مشروعًا جديدًا أولًا."
    )

else:
    # تجهيز قائمة المشاريع
    project_options = {}

    for project_item in projects:
        label = (
            f"#{project_item['id']} — "
            f"{project_item['company_name']} — "
            f"{project_item['design_type']}"
        )

        project_options[label] = project_item["id"]

    selected_label = st.selectbox(
        "اختر المشروع",
        list(project_options.keys())
    )

    selected_project_id = project_options[
        selected_label
    ]

    # قراءة المشروع المحدد
    project = get_project_by_id(
        selected_project_id
    )

    if project is None:
        st.error(
            "لم يتم العثور على المشروع داخل قاعدة البيانات."
        )

    else:
        st.subheader("ملخص المشروع")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.write(
                "**اسم الشركة:**",
                project["company_name"]
            )

        with col2:
            st.write(
                "**المجال:**",
                project["industry"]
            )

        with col3:
            st.write(
                "**نوع التصميم:**",
                project["design_type"]
            )

        st.divider()

        generate_button = st.button(
            "✨ إنشاء Prompt احترافي باستخدام Gemini",
            use_container_width=True
        )

        if generate_button:
            api_key = st.secrets.get(
                "GEMINI_API_KEY",
                ""
            )

            model_name = st.secrets.get(
                "GEMINI_MODEL",
                "gemini-3.6-flash"
            )

            if not api_key:
                st.error(
                    "لم يتم العثور على GEMINI_API_KEY "
                    "داخل ملف secrets.toml."
                )

            else:
                with st.spinner(
                    "Gemini يحلل البراند ويبني البرومبت..."
                ):
                    prompt_result = None
                    prompt_source = None

                    try:
                        # المحاولة الأساسية باستخدام Gemini
                        prompt_result = (
                            generate_professional_prompt(
                                project=project,
                                api_key=api_key,
                                model_name=model_name
                            )
                        )

                        prompt_source = "gemini"

                        st.success(
                            "✅ Gemini أنشأ البرومبت بنجاح."
                        )

                    except Exception as error:
                        # القالب الاحتياطي عند فشل Gemini
                        fallback_result = (
                            build_background_prompt(
                                project
                            )
                        )

                        prompt_result = {
                            "creative_direction": (
                                "تعذر الاتصال بـ Gemini، "
                                "لذلك تم استخدام القالب الاحتياطي."
                            ),
                            "prompt": fallback_result[
                                "prompt"
                            ],
                            "negative_prompt": fallback_result[
                                "negative_prompt"
                            ]
                        }

                        prompt_source = "fallback"

                        st.error(
                            "حدث خطأ أثناء الاتصال بـ Gemini:"
                        )

                        st.code(
                            str(error)
                        )

                        st.warning(
                            "تم استخدام القالب الاحتياطي."
                        )

                    # حفظ النتيجة مؤقتًا داخل Streamlit
                    st.session_state[
                        "creative_direction"
                    ] = prompt_result[
                        "creative_direction"
                    ]

                    st.session_state[
                        "generated_prompt"
                    ] = prompt_result[
                        "prompt"
                    ]

                    st.session_state[
                        "negative_prompt"
                    ] = prompt_result[
                        "negative_prompt"
                    ]

                    st.session_state[
                        "prompt_project_id"
                    ] = selected_project_id

                    st.session_state[
                        "prompt_source"
                    ] = prompt_source

                    # حفظ البرومبت داخل قاعدة البيانات
                    try:
                        saved_prompt_id = (
                            save_project_prompt(
                                project_id=selected_project_id,
                                creative_direction=prompt_result[
                                    "creative_direction"
                                ],
                                main_prompt=prompt_result[
                                    "prompt"
                                ],
                                prohibition_prompt=prompt_result[
                                    "negative_prompt"
                                ],
                                prompt_source=prompt_source
                            )
                        )

                        st.session_state[
                            "saved_prompt_id"
                        ] = saved_prompt_id

                        st.success(
                            f"💾 تم حفظ البرومبت داخل "
                            f"قاعدة البيانات. رقمه: "
                            f"{saved_prompt_id}"
                        )

                    except Exception as database_error:
                        st.error(
                            "تم إنشاء البرومبت، لكن حدث خطأ "
                            "أثناء حفظه في قاعدة البيانات:"
                        )

                        st.code(
                            str(database_error)
                        )

        # عرض النتيجة الخاصة بالمشروع المحدد
        if (
            st.session_state.get(
                "prompt_project_id"
            )
            == selected_project_id
        ):
            st.divider()

            prompt_source = st.session_state.get(
                "prompt_source"
            )

            if prompt_source == "gemini":
                st.success(
                    "مصدر البرومبت: Gemini AI"
                )

            else:
                st.warning(
                    "مصدر البرومبت: القالب الاحتياطي"
                )

            saved_prompt_id = st.session_state.get(
                "saved_prompt_id"
            )

            if saved_prompt_id:
                st.caption(
                    f"رقم البرومبت المحفوظ: "
                    f"{saved_prompt_id}"
                )

            st.subheader("🎨 الاتجاه الإبداعي")

            st.info(
                st.session_state[
                    "creative_direction"
                ]
            )

            st.subheader("📝 البرومبت الرئيسي")

            st.text_area(
                "تعليمات توليد الخلفية",
                value=st.session_state[
                    "generated_prompt"
                ],
                height=500
            )

            st.subheader(
                "🚫 البرومبت الإضافي لموانع الاستعمال"
            )

            st.text_area(
                "الموانع التي يجب عدم استخدامها نهائيًا",
                value=st.session_state[
                    "negative_prompt"
                ],
                height=220
            )

            st.caption(
                "تم حفظ البرومبت داخل قاعدة البيانات، "
                "ويمكن الرجوع إليه لاحقًا."
            )